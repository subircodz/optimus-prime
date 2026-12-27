import httpx

from src.engines.http.client import HttpClient


class FakeSession:
    def __init__(self, **kwargs):
        self.trust_env = True
        self.init_kwargs = kwargs
        self.calls = []
        self.closed = False

    def build_request(self, method, url, **kwargs):
        return (method, url, kwargs)

    def send(self, request, **kwargs):
        self.calls.append((request, kwargs))
        return "response"

    def close(self):
        self.closed = True


def test_http_client_disables_ambient_proxies_and_sets_connection_limits(monkeypatch):
    session = FakeSession()
    def make_client(**kwargs):
        session.init_kwargs = kwargs
        session.trust_env = kwargs["trust_env"]
        return session

    monkeypatch.setattr(
        "src.engines.http.client.httpx.Client",
        make_client,
    )

    client = HttpClient(max_connections=17)

    assert session.trust_env is False
    assert session.init_kwargs["trust_env"] is False
    assert session.init_kwargs["limits"].max_connections == 17


def test_http_client_uses_streaming_requests_and_closes_session(monkeypatch):
    session = FakeSession()
    def make_client(**kwargs):
        session.trust_env = kwargs["trust_env"]
        return session

    monkeypatch.setattr(
        "src.engines.http.client.httpx.Client",
        make_client,
    )

    client = HttpClient()
    result = client.get("https://example.com")

    assert result == "response"
    request, options = session.calls[0]
    assert request[0] == "GET"
    assert request[2]["timeout"] == 10
    assert options["stream"] is True
    assert options["follow_redirects"] is False

    client.close()
    assert session.closed is True
