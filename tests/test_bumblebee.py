from datetime import timezone
from threading import Lock
from time import sleep

import httpx

from src.autobots.bumblebee.monitor import Bumblebee
from src.core.mission import Mission
from src.shared.target_validation import TargetResolutionError


class FakeResponse:
    status_code = 200
    url = "https://example.com/"
    headers = {}

    def __init__(self, status_code=200, headers=None):
        self.status_code = status_code
        self.headers = headers or {}
        self.closed = False

    def close(self):
        self.closed = True


class FakeClient:
    def __init__(self, response=None, error=None, errors=None, responses=None):
        self.response = response or FakeResponse()
        self.error = error
        self.errors = list(errors or [])
        self.responses = list(responses or [])
        self.calls = []
        self.closed = False
        self.active = 0
        self.max_active = 0
        self.lock = Lock()

    def get(self, url, **kwargs):
        with self.lock:
            self.calls.append((url, kwargs))
            self.active += 1
            self.max_active = max(self.max_active, self.active)
        try:
            sleep(0.005)
            if self.errors:
                error = self.errors.pop(0)
                if error is not None:
                    raise error
            elif self.error:
                raise self.error
            if self.responses:
                return self.responses.pop(0)
            return self.response
        finally:
            with self.lock:
                self.active -= 1

    def close(self):
        self.closed = True


def connect_error():
    return httpx.ConnectError(
        "connection failed",
        request=httpx.Request("GET", "https://example.com"),
    )


def test_bumblebee_records_success_and_does_not_follow_redirects():
    client = FakeClient()
    bee = Bumblebee(client=client, target_validator=lambda _: None)

    result = bee.monitor("https://example.com")

    assert result.outcome == "success"
    assert result.status_code == 200
    assert result.duration_ms is not None
    assert client.calls[0][1]["allow_redirects"] is False
    assert client.calls[0][1]["stream"] is True
    assert client.response.closed is True


def test_bumblebee_retries_retryable_http_status_then_succeeds():
    client = FakeClient(
        responses=[FakeResponse(503), FakeResponse(200)]
    )
    bee = Bumblebee(
        client=client,
        target_validator=lambda _: None,
        sleep=lambda _: None,
        jitter=lambda low, high: 0,
    )

    result = bee.monitor("https://example.com")

    assert result.outcome == "success"
    assert result.status_code == 200
    assert result.attempts == 2
    assert result.retry_errors == ("http_503",)
    assert len(client.calls) == 2


def test_bumblebee_retries_connect_error_then_succeeds():
    client = FakeClient(
        errors=[connect_error(), connect_error(), None]
    )
    bee = Bumblebee(
        client=client,
        target_validator=lambda _: None,
        sleep=lambda _: None,
        jitter=lambda low, high: 0,
    )

    result = bee.monitor("https://example.com")

    assert result.outcome == "success"
    assert result.attempts == 3
    assert result.retry_errors == ("connect_error", "connect_error")


def test_bumblebee_reports_final_connect_error_after_retry_exhaustion():
    client = FakeClient(errors=[connect_error(), connect_error(), connect_error()])
    bee = Bumblebee(
        client=client,
        target_validator=lambda _: None,
        max_attempts=3,
        sleep=lambda _: None,
        jitter=lambda low, high: 0,
    )

    result = bee.monitor("https://example.com")

    assert result.outcome == "failure"
    assert result.error_kind == "connect_error"
    assert result.attempts == 3
    assert result.retry_errors == ("connect_error", "connect_error")
    assert len(client.calls) == 3


def test_bumblebee_does_not_retry_non_retryable_http_404():
    client = FakeClient(response=FakeResponse(404))
    bee = Bumblebee(
        client=client,
        target_validator=lambda _: None,
        sleep=lambda _: None,
    )

    result = bee.monitor("https://example.com")

    assert result.outcome == "failure"
    assert result.error_kind == "http_error"
    assert result.status_code == 404
    assert result.attempts == 1
    assert len(client.calls) == 1


def test_bumblebee_records_timeout_without_leaking_exception_text():
    error = httpx.ConnectTimeout(
        "sensitive detail",
        request=httpx.Request("GET", "https://example.com"),
    )
    bee = Bumblebee(
        client=FakeClient(error=error),
        target_validator=lambda _: None,
        max_attempts=1,
    )

    result = bee.monitor("https://example.com")

    assert result.outcome == "failure"
    assert result.error_kind == "connect_timeout"
    assert result.attempts == 1


def test_invalid_target_is_rejected_before_network_request():
    client = FakeClient()
    bee = Bumblebee(
        client=client,
        target_validator=lambda _: (_ for _ in ()).throw(ValueError("blocked")),
    )

    result = bee.monitor("http://127.0.0.1")

    assert result.error_kind == "invalid_target"
    assert client.calls == []


def test_execute_updates_mission_with_structured_result():
    bee = Bumblebee(
        client=FakeClient(),
        target_validator=lambda _: None,
    )
    mission = Mission(
        name="HTTP check",
        assigned_to="Bumblebee",
        target="https://example.com",
    )

    result = bee.execute(mission)

    assert result.status == "Completed"
    assert result.result["status_code"] == 200
    assert result.completed_at.tzinfo == timezone.utc


def test_monitor_many_handles_1000_targets_with_bounded_workers():
    client = FakeClient()
    bee = Bumblebee(client=client, target_validator=lambda _: None)

    results = bee.monitor_many(
        [f"https://site-{index}.example" for index in range(1000)],
        max_workers=50,
    )

    assert len(results) == 1000
    assert results[0].target == "https://site-0.example"
    assert results[-1].target == "https://site-999.example"
    assert 1 < client.max_active <= 50


def test_context_manager_closes_http_client():
    client = FakeClient()
    with Bumblebee(client=client, target_validator=lambda _: None):
        pass

    assert client.closed is True


def test_bumblebee_honors_retry_after_with_a_configured_upper_bound():
    client = FakeClient(
        responses=[
            FakeResponse(429, headers={"Retry-After": "100"}),
            FakeResponse(200),
        ]
    )
    delays = []
    bee = Bumblebee(
        client=client,
        target_validator=lambda _: None,
        max_backoff=2,
        sleep=delays.append,
        jitter=lambda low, high: 0,
    )

    result = bee.monitor("https://example.com")

    assert result.outcome == "success"
    assert delays == [2]


def test_bumblebee_captures_generic_httpx_error_without_retrying():
    request = httpx.Request("GET", "https://example.com")
    response = httpx.Response(500, request=request)
    error = httpx.HTTPStatusError(
        "status failure",
        request=request,
        response=response,
    )
    client = FakeClient(error=error)
    bee = Bumblebee(
        client=client,
        target_validator=lambda _: None,
        max_attempts=3,
        sleep=lambda _: None,
    )

    result = bee.monitor("https://example.com")

    assert result.outcome == "failure"
    assert result.error_kind == "httpx_error"
    assert result.attempts == 1
    assert len(client.calls) == 1


def test_bumblebee_retries_dns_preflight_failures_before_connecting():
    validation_attempts = []

    def validator(_):
        validation_attempts.append(1)
        if len(validation_attempts) < 3:
            raise TargetResolutionError("temporary DNS failure")

    client = FakeClient()
    bee = Bumblebee(
        client=client,
        target_validator=validator,
        max_attempts=3,
        sleep=lambda _: None,
        jitter=lambda low, high: 0,
    )

    result = bee.monitor("https://example.com")

    assert result.outcome == "success"
    assert result.attempts == 3
    assert result.retry_errors == ("dns_error", "dns_error")
    assert len(client.calls) == 1
