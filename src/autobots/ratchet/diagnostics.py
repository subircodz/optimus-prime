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
            if observation.status_code in {300, 301, 302, 303, 307, 308}:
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
            summary = "The HTTP check completed without a recorded failure."
            if observation.attempts > 1:
                summary += (
                    f" It succeeded on attempt {observation.attempts} after: "
                    f"{', '.join(observation.retry_errors)}."
                )
            return Diagnostic(
                observation_id=observation.id,
                rule_id="HTTP-HEALTHY-001",
                category="http_healthy",
                severity="info",
                summary=summary,
            )

        if observation.error_kind in {"invalid_target", "invalid_url"}:
            rule_id = "POLICY-TARGET-001"
            category = "target_rejected"
            severity = "warning"
            summary = "The target was rejected by the local URL safety policy."
        elif observation.error_kind in {
            "timeout", "connect_timeout", "read_timeout", "write_timeout"
        }:
            rule_id = "HTTP-TIMEOUT-001"
            category = "request_timeout"
            severity = "error"
            summary = "The HTTP request timed out after its configured retry policy."
        elif observation.error_kind in {"connect_error", "connection_error"}:
            rule_id = "HTTP-CONNECTION-001"
            category = "connection_failure"
            severity = "error"
            summary = "HTTPX could not establish a connection after the retry policy."
        elif observation.error_kind == "dns_error":
            rule_id = "HTTP-DNS-001"
            category = "dns_resolution_failure"
            severity = "error"
            summary = "DNS resolution failed after the retry policy."
        elif observation.error_kind == "tls_error":
            rule_id = "HTTP-TLS-001"
            category = "tls_failure"
            severity = "error"
            summary = "The TLS connection could not be validated; this is not retried."
        elif observation.error_kind == "remote_protocol_error":
            rule_id = "HTTP-PROTOCOL-001"
            category = "remote_protocol_failure"
            severity = "error"
            summary = "The remote server ended or violated the HTTP protocol exchange."
        elif observation.error_kind == "network_error":
            rule_id = "HTTP-NETWORK-001"
            category = "network_failure"
            severity = "error"
            summary = "The network transport failed after the retry policy."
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
        elif observation.error_kind in {"pool_timeout", "request_error", "httpx_error"}:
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

        if observation.attempts > 1:
            retry_summary = (
                f" Attempts: {observation.attempts}. "
                f"Earlier failures: {', '.join(observation.retry_errors) or 'none'}."
            )
            summary += retry_summary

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
