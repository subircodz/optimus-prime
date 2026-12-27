"""Ironhide: enforce the local target-safety policy before monitoring."""

from datetime import datetime, timezone
from typing import Callable

from src.autobots.base import Autobot
from src.core.mission import Mission
from src.models.security_assessment import SecurityAssessment
from src.shared.target_validation import sanitize_url, validate_target


class Ironhide(Autobot):
    """Gate monitoring missions using the shared URL safety policy."""

    name = "Ironhide"

    def __init__(
        self,
        target_validator: Callable[[str], None] | None = None,
    ) -> None:
        self._target_validator = target_validator or validate_target

    def inspect(self, target: str) -> SecurityAssessment:
        """Assess whether a target passes the local outbound URL policy."""

        safe_target = sanitize_url(target)
        try:
            self._target_validator(target)
        except ValueError:
            return SecurityAssessment(
                target=safe_target,
                allowed=False,
                rule_id="TARGET-BLOCKED-001",
                severity="warning",
                summary="Target blocked by the local URL safety policy.",
            )

        return SecurityAssessment(
            target=safe_target,
            allowed=True,
            rule_id="TARGET-ALLOWED-001",
            severity="info",
            summary=(
                "Target passed local URL safety checks. This is not a "
                "production-grade SSRF guarantee."
            ),
        )

    def execute(self, mission: Mission) -> Mission:
        """Run the security gate and attach its structured assessment."""

        assessment = self.inspect(mission.target)
        mission.result = {"security_assessment": assessment.to_dict()}
        mission.status = "Completed" if assessment.allowed else "Rejected"
        mission.completed_at = datetime.now(timezone.utc)
        return mission
