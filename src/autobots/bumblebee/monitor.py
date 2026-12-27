"""Bumblebee: bounded, concurrent HTTP monitoring with transient retries."""

import random
import socket
import ssl
from email.utils import parsedate_to_datetime
import time
from concurrent.futures import FIRST_COMPLETED, Future, ThreadPoolExecutor, wait
from datetime import datetime, timezone
from time import monotonic
from typing import Callable, Iterable

import httpx

from src.autobots.base import Autobot
from src.core.mission import Mission
from src.engines.http.client import HttpClient
from src.models.observation import Observation
from src.shared.target_validation import (
    TargetResolutionError,
    sanitize_url,
    validate_target,
)


class Bumblebee(Autobot):
    """Collect HTTP observations using pooled connections and bounded workers."""

    name = "Bumblebee"
    RETRYABLE_STATUS_CODES = {408, 425, 429, 500, 502, 503, 504}
    MAX_WORKERS = 200

    def __init__(
        self,
        client: HttpClient | None = None,
        target_validator: Callable[[str], None] | None = None,
        max_attempts: int = 3,
        timeout: float = 10.0,
        max_connections: int = 50,
        backoff_base: float = 0.25,
        max_backoff: float = 5.0,
        sleep: Callable[[float], None] = time.sleep,
        jitter: Callable[[float, float], float] = random.uniform,
    ) -> None:
        if max_attempts < 1:
            raise ValueError("max_attempts must be at least 1")
        if backoff_base < 0 or max_backoff < 0:
            raise ValueError("backoff values cannot be negative")
        if max_connections < 1 or max_connections > self.MAX_WORKERS:
            raise ValueError(f"max_connections must be between 1 and {self.MAX_WORKERS}")

        self._client = client or HttpClient(
            timeout=timeout,
            max_connections=max_connections,
        )
        self._target_validator = target_validator or validate_target
        self._max_attempts = max_attempts
        self._timeout = timeout
        self._backoff_base = backoff_base
        self._max_backoff = max_backoff
        self._sleep = sleep
        self._jitter = jitter

    def __enter__(self) -> "Bumblebee":
        return self

    def __exit__(self, exc_type, exc_value, traceback) -> None:
        close = getattr(self._client, "close", None)
        if callable(close):
            close()

    def _delay(self, attempt: int, retry_after: str | None = None) -> None:
        """Apply bounded backoff, honoring a valid server Retry-After hint."""

        requested_delay: float | None = None
        if retry_after:
            try:
                requested_delay = float(retry_after)
            except ValueError:
                try:
                    retry_at = parsedate_to_datetime(retry_after)
                    if retry_at.tzinfo is None:
                        retry_at = retry_at.replace(tzinfo=timezone.utc)
                    requested_delay = (
                        retry_at - datetime.now(timezone.utc)
                    ).total_seconds()
                except (TypeError, ValueError, OverflowError):
                    requested_delay = None

        if requested_delay is not None:
            self._sleep(min(self._max_backoff, max(0.0, requested_delay)))
            return

        exponential = self._backoff_base * (2 ** (attempt - 1))
        delay = min(
            self._max_backoff,
            exponential + self._jitter(0.0, self._backoff_base),
        )
        self._sleep(delay)

    @staticmethod
    def _exception_category(error: httpx.RequestError) -> tuple[str, bool]:
        """Return a safe category and whether the failure is worth retrying."""

        cause = error.__cause__
        while cause is not None:
            if isinstance(cause, ssl.SSLError):
                return "tls_error", False
            if isinstance(cause, socket.gaierror):
                return "dns_error", True
            cause = cause.__cause__ or cause.__context__
        if isinstance(error, httpx.ConnectTimeout):
            return "connect_timeout", True
        if isinstance(error, httpx.ConnectError):
            return "connect_error", True
        if isinstance(error, httpx.ReadTimeout):
            return "read_timeout", True
        if isinstance(error, httpx.WriteTimeout):
            return "write_timeout", True
        if isinstance(error, httpx.PoolTimeout):
            return "pool_timeout", False
        if isinstance(error, httpx.RemoteProtocolError):
            return "remote_protocol_error", True
        if isinstance(error, httpx.TimeoutException):
            return "timeout", True
        if isinstance(error, httpx.NetworkError):
            return "network_error", True
        return "request_error", False

    def monitor(self, target: str) -> Observation:
        """Check one target, retrying transient DNS, transport and HTTP failures."""

        observed_at = datetime.now(timezone.utc)
        safe_target = sanitize_url(target)
        started = monotonic()
        retry_errors: list[str] = []
        final_error: str | None = None

        for attempt in range(1, self._max_attempts + 1):
            response = None
            try:
                # Revalidate before each attempt. A DNS failure is transient;
                # a private/reserved address remains a permanent policy block.
                self._target_validator(target)
                response = self._client.get(
                    target,
                    timeout=self._timeout,
                    allow_redirects=False,
                    stream=True,
                )
                status_code = response.status_code

                if (
                    status_code in self.RETRYABLE_STATUS_CODES
                    and attempt < self._max_attempts
                ):
                    retry_errors.append(f"http_{status_code}")
                    retry_after = response.headers.get("Retry-After")
                    response.close()
                    response = None
                    self._delay(attempt, retry_after)
                    continue

                duration_ms = (monotonic() - started) * 1000
                return Observation(
                    target=safe_target,
                    check_type="http",
                    outcome="success" if status_code < 400 else "failure",
                    observed_at=observed_at,
                    duration_ms=duration_ms,
                    status_code=status_code,
                    final_url=sanitize_url(str(response.url)),
                    redirect_location=(
                        sanitize_url(response.headers["Location"])
                        if response.headers.get("Location")
                        else None
                    ),
                    error_kind="http_error" if status_code >= 400 else None,
                    attempts=attempt,
                    retry_errors=tuple(retry_errors),
                )
            except httpx.InvalidURL:
                final_error = "invalid_url"
                break
            except TargetResolutionError:
                final_error = "dns_error"
                if attempt < self._max_attempts:
                    retry_errors.append(final_error)
                    self._delay(attempt)
                    continue
                break
            except ValueError:
                return Observation(
                    target=safe_target,
                    check_type="http",
                    outcome="failure",
                    observed_at=observed_at,
                    duration_ms=(monotonic() - started) * 1000,
                    error_kind="invalid_target",
                    attempts=attempt,
                    retry_errors=tuple(retry_errors),
                )
            except httpx.RequestError as exc:
                final_error, retryable = self._exception_category(exc)
                if retryable and attempt < self._max_attempts:
                    retry_errors.append(final_error)
                    self._delay(attempt)
                    continue
                break
            except httpx.HTTPError:
                final_error = "httpx_error"
                break
            finally:
                if response is not None:
                    response.close()

        return Observation(
            target=safe_target,
            check_type="http",
            outcome="failure",
            observed_at=observed_at,
            duration_ms=(monotonic() - started) * 1000,
            error_kind=final_error or "request_error",
            attempts=min(self._max_attempts, len(retry_errors) + 1),
            retry_errors=tuple(retry_errors),
        )

    def monitor_many(
        self,
        targets: Iterable[str],
        max_workers: int = 50,
    ) -> list[Observation]:
        """Monitor targets with bounded workers and bounded pending futures.

        Results preserve input order. At most two tasks per worker are submitted
        at a time, so a large input does not create an unbounded future queue.
        """

        if max_workers < 1 or max_workers > self.MAX_WORKERS:
            raise ValueError(f"max_workers must be between 1 and {self.MAX_WORKERS}")

        target_list = list(targets)
        if not target_list:
            return []

        results: list[Observation | None] = [None] * len(target_list)
        target_iter = iter(enumerate(target_list))
        pending: dict[Future[Observation], int] = {}

        with ThreadPoolExecutor(
            max_workers=max_workers,
            thread_name_prefix="bumblebee",
        ) as executor:
            def fill_queue() -> None:
                while len(pending) < max_workers * 2:
                    try:
                        index, target = next(target_iter)
                    except StopIteration:
                        break
                    pending[executor.submit(self.monitor, target)] = index

            fill_queue()
            while pending:
                completed, _ = wait(pending, return_when=FIRST_COMPLETED)
                for future in completed:
                    index = pending.pop(future)
                    results[index] = future.result()
                fill_queue()

        return [item for item in results if item is not None]

    def execute(self, mission: Mission) -> Mission:
        """Execute one HTTP check and attach its structured result to a mission."""

        observation = self.monitor(mission.target)
        mission.result = observation.to_dict()
        mission.completed_at = datetime.now(timezone.utc)
        mission.status = (
            "Completed" if observation.outcome == "success" else "Failed"
        )
        mission.error = observation.error_kind
        return mission
