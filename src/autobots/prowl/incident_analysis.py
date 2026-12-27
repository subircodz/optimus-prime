"""Prowl: deterministic correlation of monitoring failures."""

from datetime import datetime, timezone
from typing import Mapping, Sequence

from src.autobots.base import Autobot
from src.core.mission import Mission
from src.models.incident import Incident
from src.models.observation import Observation


class Prowl(Autobot):
    """Group nearby failure observations into explicitly unconfirmed incidents."""

    name = "Prowl"
    DEFAULT_WINDOW_SECONDS = 300

    def analyze(
        self,
        observations: Sequence[Observation],
        window_seconds: int = DEFAULT_WINDOW_SECONDS,
    ) -> list[Incident]:
        """Group failures separated by no more than the configured time window."""

        if window_seconds < 0:
            raise ValueError("window_seconds cannot be negative")

        failures = sorted(
            (item for item in observations if item.outcome == "failure"),
            key=lambda item: item.observed_at,
        )
        clusters: list[list[Observation]] = []

        for observation in failures:
            if not clusters:
                clusters.append([observation])
                continue

            cluster_start = clusters[-1][0]
            gap = (
                observation.observed_at - cluster_start.observed_at
            ).total_seconds()
            if gap <= window_seconds:
                clusters[-1].append(observation)
            else:
                clusters.append([observation])

        return [self._build_incident(cluster, window_seconds) for cluster in clusters]

    @staticmethod
    def _build_incident(
        observations: list[Observation],
        window_seconds: int,
    ) -> Incident:
        targets = tuple(sorted({item.target for item in observations}))
        observation_ids = tuple(item.id for item in observations)
        timeline = tuple(
            {
                "observation_id": item.id,
                "target": item.target,
                "observed_at": item.observed_at.astimezone(timezone.utc).isoformat(),
                "status_code": item.status_code,
                "error_kind": item.error_kind,
            }
            for item in observations
        )

        if len(targets) > 1:
            rule = "TIME-WINDOW-MULTI-TARGET"
            hypothesis = (
                f"{len(targets)} targets failed within a {window_seconds}-second "
                "correlation window. A shared dependency or network condition "
                "is possible, but timing alone does not establish causation."
            )
        else:
            rule = "TIME-WINDOW-SINGLE-TARGET"
            hypothesis = (
                "Repeated failures were recorded for this target. The available "
                "observations do not establish the underlying cause."
            )

        return Incident(
            first_seen=observations[0].observed_at,
            last_seen=observations[-1].observed_at,
            affected_targets=targets,
            observation_ids=observation_ids,
            timeline=timeline,
            correlation_rule=rule,
            hypothesis=hypothesis,
        )

    def execute(self, mission: Mission) -> Mission:
        """Analyze serialized observations supplied by the mission coordinator."""

        raw_observations = mission.result.get("observations")
        if not isinstance(raw_observations, list):
            raise ValueError("Prowl requires an observations list in mission.result")
        if not all(isinstance(item, Mapping) for item in raw_observations):
            raise ValueError("Every Prowl observation must be a mapping")

        observations = [
            Observation.from_dict(item) for item in raw_observations
        ]
        incidents = self.analyze(observations)
        mission.result = {
            "incidents": [incident.to_dict() for incident in incidents],
            "incident_count": len(incidents),
        }
        mission.status = "Completed"
        mission.completed_at = datetime.now(timezone.utc)
        return mission
