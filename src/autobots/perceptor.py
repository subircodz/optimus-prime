"""Perceptor: deterministic service metrics and robust anomaly signals."""

from collections import Counter
from datetime import datetime, timezone
from math import ceil, isfinite
from statistics import median
from typing import Mapping, Sequence

from src.autobots.base import Autobot
from src.core.mission import Mission
from src.models.observation import Observation


class Perceptor(Autobot):
    """Summarize observations and flag latency outliers using median/MAD."""

    name = "Perceptor"
    MAX_OBSERVATIONS = 100_000

    def analyze(self, observations: Sequence[Observation]) -> dict[str, object]:
        if len(observations) > self.MAX_OBSERVATIONS:
            raise ValueError("Too many observations for one analysis")

        total = len(observations)
        successes = sum(item.outcome == "success" for item in observations)
        failures = total - successes
        error_counts = Counter(
            item.error_kind or "unspecified"
            for item in observations
            if item.outcome == "failure"
        )
        latencies = [
            float(item.duration_ms)
            for item in observations
            if item.duration_ms is not None
            and isfinite(float(item.duration_ms))
            and float(item.duration_ms) >= 0
        ]
        latency: dict[str, object] = {
            "sample_count": len(latencies),
            "median_ms": None,
            "p95_ms": None,
            "mad_ms": None,
        }
        anomalies: list[dict[str, object]] = []
        if latencies:
            center = median(latencies)
            mad = median([abs(value - center) for value in latencies])
            ordered = sorted(latencies)
            p95 = ordered[max(0, ceil(0.95 * len(ordered)) - 1)]
            latency.update({
                "median_ms": round(center, 3),
                "p95_ms": round(p95, 3),
                "mad_ms": round(mad, 3),
            })
            threshold = center + (6 * mad if mad else 0)
            if mad == 0:
                threshold = center * 3 if center else 0
            anomalies = [
                {
                    "observation_id": item.id,
                    "target": item.target,
                    "duration_ms": item.duration_ms,
                    "threshold_ms": round(threshold, 3),
                    "rule": "MEDIAN_ABSOLUTE_DEVIATION",
                }
                for item in observations
                if item.duration_ms is not None
                and float(item.duration_ms) > threshold
            ]

        return {
            "observation_count": total,
            "success_count": successes,
            "failure_count": failures,
            "success_rate_percent": round(successes / total * 100, 2) if total else None,
            "failure_rate_percent": round(failures / total * 100, 2) if total else None,
            "failures_by_error_kind": dict(sorted(error_counts.items())),
            "latency": latency,
            "latency_anomalies": anomalies,
            "limitations": [
                "Metrics describe only the supplied observation window.",
                "A latency outlier is a statistical signal, not proof of an incident cause.",
                "No forecast is produced from a single observation window.",
            ],
        }

    def execute(self, mission: Mission) -> Mission:
        """Analyze serialized observations supplied in the mission."""
        raw = mission.result.get("observations")
        if not isinstance(raw, list) or not all(
            isinstance(item, Mapping) for item in raw
        ):
            raise ValueError("Perceptor requires an observations list of mappings")
        observations = [Observation.from_dict(item) for item in raw]
        mission.result = self.analyze(observations)
        mission.status = "Completed"
        mission.completed_at = datetime.now(timezone.utc)
        return mission
