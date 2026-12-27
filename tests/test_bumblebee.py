from datetime import timezone

import requests

from src.autobots.bumblebee.monitor import Bumblebee
from src.core.mission import Mission


class FakeResponse:
    status_code = 200
    url = "https://example.com/"
    headers = {}

    def __init__(self):
        self.closed = False

    def close(self):
        self.closed = True


class FakeClient:
    def __init__(self, response=None, error=None):
        self.response = response or FakeResponse()
        self.error = error
        self.calls = []
        self.closed = False

    def get(self, url, **kwargs):
        self.calls.append((url, kwargs))
        if self.error:
            raise self.error
        return self.response

    def close(self):
        self.closed = True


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


def test_bumblebee_records_http_error():
    response = FakeResponse()
    response.status_code = 503
    bee = Bumblebee(
        client=FakeClient(response=response),
        target_validator=lambda _: None,
    )

    result = bee.monitor("https://example.com")

    assert result.outcome == "failure"
    assert result.error_kind == "http_error"
    assert result.status_code == 503


def test_bumblebee_records_timeout_without_leaking_exception_text():
    bee = Bumblebee(
        client=FakeClient(error=requests.Timeout("sensitive detail")),
        target_validator=lambda _: None,
    )

    result = bee.monitor("https://example.com")

    assert result.outcome == "failure"
    assert result.error_kind == "timeout"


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


def test_context_manager_closes_http_client():
    client = FakeClient()
    with Bumblebee(client=client, target_validator=lambda _: None):
        pass

    assert client.closed is True
