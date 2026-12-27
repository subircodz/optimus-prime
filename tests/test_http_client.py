from src.engines.http.client import HttpClient


class FakeSession:
    def __init__(self):
        self.trust_env = True
        self.calls = []
        self.closed = False

    def get(self, url, **kwargs):
        self.calls.append((url, kwargs))
        return "response"

    def close(self):
        self.closed = True


def test_http_client_ignores_ambient_proxy_configuration(monkeypatch):
    session = FakeSession()
    monkeypatch.setattr(
        "src.engines.http.client.requests.Session",
        lambda: session,
    )

    client = HttpClient()

    assert session.trust_env is False


def test_http_client_applies_default_timeout_and_closes_session(monkeypatch):
    session = FakeSession()
    monkeypatch.setattr(
        "src.engines.http.client.requests.Session",
        lambda: session,
    )

    client = HttpClient()
    result = client.get("https://example.com")

    assert result == "response"
    assert session.calls[0][1]["timeout"] == 10

    client.close()
    assert session.closed is True
