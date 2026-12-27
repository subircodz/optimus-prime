"""Ironhide: enforce target safety with bounded DNS-resolution retries."""

import random
import time
from datetime import datetime, timezone
from typing import Callable

from src.autobots.base import Autobot
from src.core.mission import Mission
from src.models.security_assessment import SecurityAssessment
from src.shared.target_validation import (
    TargetResolutionError,
    sanitize_url,
    validate_target,
)


class Ironhide(Autobot):
    """Gate monitoring missions using the local outbound URL safety policy."""

    name = "Ironhide"

    def __init__(
        self,
        target_validator: Callable[[str], None] | None = None,
        max_attempts: int = 3,
        backoff_base: float = 0.25,
        sleep: Callable[[float], None] = time.sleep,
        jitter: Callable[[float, float], float] = random.uniform,
    ) -> None:
        if max_attempts < 1:
            raise ValueError("max_attempts must be at least 1")
        if backoff_base < 0:
            raise ValueError("backoff_base cannot be negative")
        self._target_validator = target_validator or validate_target
        self._max_attempts = max_attempts
        self._backoff_base = backoff_base
        self._sleep = sleep
        self._jitter = jitter

    def _delay(self, attempt: int) -> None:
        delay = min(5.0, self._backoff_base * (2 ** (attempt - 1)))
        self._sleep(
            min(5.0, delay + self._jitter(0.0, self._backoff_base))
        )

    def inspect(self, target: str) -> SecurityAssessment:
        """Assess a target; retry DNS lookup failures but never relax safety rules."""

        safe_target = sanitize_url(target)
        retry_errors: list[str] = []

        for attempt in range(1, self._max_attempts + 1):
            try:
                self._target_validator(target)
            except TargetResolutionError:
                if attempt < self._max_attempts:
                    retry_errors.append("dns_error")
                    self._delay(attempt)
                    continue
                return SecurityAssessment(
                    target=safe_target,
                    allowed=False,
                    rule_id="TARGET-DNS-001",
                    severity="warning",
                    summary=(
                        "DNS resolution failed after the configured safety "
                        "validation retries. No HTTP request was made."
                    ),
                    attempts=attempt,
                    retry_errors=tuple(retry_errors),
                )
            except ValueError:
                return SecurityAssessment(
                    target=safe_target,
                    allowed=False,
                    rule_id="TARGET-BLOCKED-001",
                    severity="warning",
                    summary="Target blocked by the local URL safety policy.",
                    attempts=attempt,
                    retry_errors=tuple(retry_errors),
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
                attempts=attempt,
                retry_errors=tuple(retry_errors),
            )

        raise RuntimeError("Ironhide safety assessment ended unexpectedly")

    def execute(self, mission: Mission) -> Mission:
        """Run the security gate and attach its structured assessment."""

        assessment = self.inspect(mission.target)
        mission.result = {"security_assessment": assessment.to_dict()}
        mission.status = "Completed" if assessment.allowed else "Rejected"
        mission.completed_at = datetime.now(timezone.utc)
        return mission
