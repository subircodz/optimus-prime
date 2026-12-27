"""Ratchet: deterministic technical classification of observations."""

from datetime import datetime, timezone
from typing import Mapping

from src.autobots.base import Autobot
from src.core.mission import Mission
from src.models.diagnostic import Diagnostic
from src.models.observation import Observation


class Ratchet(Autobot):
    """Classify monitoring outcomes without claiming unsupported root causes."""

    name = "Ratchet"

    def diagnose(self, observation: Observation) -> Diagnostic:
        """Apply a stable rule to one observation and cite its evidence ID."""

        if observation.outcome == "success":
            if observation.status_code is not None and 300 <= observation.status_code < 400:
                return Diagnostic(
                    observation_id=observation.id,
                    rule_id="HTTP-REDIRECT-001",
                    category="redirect_response",
                    severity="info",
                    summary=(
                        "The server returned a redirect. Bumblebee did not "
                        "follow it, so the destination was not checked."
                    ),
                )
            return Diagnostic(
                observation_id=observation.id,
                rule_id="HTTP-HEALTHY-001",
                category="http_healthy",
                severity="info",
                summary="The HTTP check completed without a recorded failure.",
            )

        if observation.error_kind == "invalid_target":
            rule_id = "POLICY-TARGET-001"
            category = "target_rejected"
            severity = "warning"
            summary = "The target was rejected by the local URL safety policy."
        elif observation.error_kind == "timeout":
            rule_id = "HTTP-TIMEOUT-001"
            category = "request_timeout"
            severity = "error"
            summary = "The HTTP request exceeded its configured timeout."
        elif observation.error_kind == "connection_error":
            rule_id = "HTTP-CONNECTION-001"
            category = "connection_failure"
            severity = "error"
            summary = "The HTTP transport could not establish a connection."
        elif observation.error_kind == "http_error":
            if observation.status_code is not None and observation.status_code >= 500:
                rule_id = "HTTP-SERVER-001"
                category = "server_error_response"
                severity = "error"
                summary = (
                    f"The server returned HTTP {observation.status_code}. "
                    "The underlying cause is not established."
                )
            else:
                rule_id = "HTTP-CLIENT-001"
                category = "client_error_response"
                severity = "warning"
                summary = (
                    f"The target returned HTTP {observation.status_code}. "
                    "This check cannot determine whether the response is "
                    "expected for the application."
                )
        elif observation.error_kind == "request_error":
            rule_id = "HTTP-TRANSPORT-001"
            category = "transport_error"
            severity = "error"
            summary = "The HTTP client reported a request-level error."
        else:
            rule_id = "HTTP-UNKNOWN-001"
            category = "unknown_failure"
            severity = "warning"
            summary = (
                "The check failed, but the available observation is not "
                "specific enough to classify the failure."
            )

        return Diagnostic(
            observation_id=observation.id,
            rule_id=rule_id,
            category=category,
            severity=severity,
            summary=summary,
        )

    def execute(self, mission: Mission) -> Mission:
        """Read an observation from mission input and return its diagnosis."""

        raw_observation = mission.result.get("observation")
        if not isinstance(raw_observation, Mapping):
            raise ValueError("Ratchet requires an observation in mission.result")

        observation = Observation.from_dict(raw_observation)
        diagnostic = self.diagnose(observation)

        mission.result = {"diagnostic": diagnostic.to_dict()}
        mission.status = "Completed"
        mission.completed_at = datetime.now(timezone.utc)
        return mission
