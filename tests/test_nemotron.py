import httpx
import pytest

from src.engines.intelligence.nemotron import NemotronClient, NemotronError


def test_nemotron_uses_configured_model_and_parses_completion(monkeypatch):
    monkeypatch.setenv("NVIDIA_API_KEY", "test-key")
    client = NemotronClient()
    seen = {}

    class Response:
        def raise_for_status(self):
            return None

        def json(self):
            return {"choices": [{"message": {"content": "Evidence-led review"}}]}

    class FakeClient:
        def __init__(self, timeout):
            seen["timeout"] = timeout

        def __enter__(self):
            return self

        def __exit__(self, *args):
            return None

        def post(self, url, headers, json):
            seen.update({"url": url, "headers": headers, "payload": json})
            return Response()

    monkeypatch.setattr(httpx, "Client", FakeClient)
    assert client.review({"observation_count": 1}) == "Evidence-led review"
    assert seen["payload"]["model"] == "nvidia/nemotron-3-ultra-550b-a55b"
    assert seen["headers"]["Authorization"] == "Bearer test-key"


def test_nemotron_requires_api_key(monkeypatch):
    monkeypatch.delenv("NVIDIA_API_KEY", raising=False)
    with pytest.raises(NemotronError, match="NVIDIA_API_KEY"):
        NemotronClient()
