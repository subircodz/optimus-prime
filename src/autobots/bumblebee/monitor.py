"""Bumblebee: HTTP availability and response monitoring."""

from datetime import datetime, timezone
from time import monotonic
from typing import Callable

import requests

from src.autobots.base import Autobot
from src.core.mission import Mission
from src.engines.http.client import HttpClient
from src.models.observation import Observation
from src.shared.target_validation import sanitize_url, validate_target


class Bumblebee(Autobot):
    """Collect one HTTP observation for a validated website target."""

    name = "Bumblebee"

    def __init__(
        self,
        client: HttpClient | None = None,
        target_validator: Callable[[str], None] | None = None,
    ) -> None:
        self._client = client or HttpClient()
        self._target_validator = target_validator

    def __enter__(self) -> "Bumblebee":
        return self

    def __exit__(self, exc_type, exc_value, traceback) -> None:
        close = getattr(self._client, "close", None)
        if callable(close):
            close()

    def monitor(self, target: str) -> Observation:
        """Perform one bounded HTTP check without downloading the response body."""

        observed_at = datetime.now(timezone.utc)
        safe_target = sanitize_url(target)

        try:
            (self._target_validator or validate_target)(target)
        except ValueError:
            return Observation(
                target=safe_target,
                check_type="http",
                outcome="failure",
                observed_at=observed_at,
                error_kind="invalid_target",
            )

        started = monotonic()
        try:
            response = self._client.get(
                target,
                timeout=10,
                allow_redirects=False,
                stream=True,
            )
            try:
                duration_ms = (monotonic() - started) * 1000
                status_code = response.status_code
                redirect_location = response.headers.get("Location")
                return Observation(
                    target=safe_target,
                    check_type="http",
                    outcome="success" if status_code < 400 else "failure",
                    observed_at=observed_at,
                    duration_ms=duration_ms,
                    status_code=status_code,
                    final_url=sanitize_url(response.url),
                    redirect_location=(
                        sanitize_url(redirect_location)
                        if redirect_location
                        else None
                    ),
                    error_kind="http_error" if status_code >= 400 else None,
                )
            finally:
                response.close()
        except requests.Timeout:
            error_kind = "timeout"
        except requests.ConnectionError:
            error_kind = "connection_error"
        except requests.RequestException:
            error_kind = "request_error"

        duration_ms = (monotonic() - started) * 1000
        return Observation(
            target=safe_target,
            check_type="http",
            outcome="failure",
            observed_at=observed_at,
            duration_ms=duration_ms,
            error_kind=error_kind,
        )

    def execute(self, mission: Mission) -> Mission:
        """Execute an HTTP check and attach its structured result to a mission."""

        observation = self.monitor(mission.target)
        mission.result = observation.to_dict()
        mission.completed_at = datetime.now(timezone.utc)
        mission.status = (
            "Completed" if observation.outcome == "success" else "Failed"
        )
        mission.error = observation.error_kind
        return mission
