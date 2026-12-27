import pytest

from scripts.download_tranco_targets import download_targets


class FakeResponse:
    def __init__(self, text: str):
        self.text = text

    def raise_for_status(self):
        return None


class FakeClient:
    def __init__(self, **kwargs):
        self.calls = 0

    def __enter__(self):
        return self

    def __exit__(self, *args):
        return None

    def get(self, url: str):
        self.calls += 1
        if url.endswith("/top-1m-id"):
            return FakeResponse("abc123")
        return FakeResponse("1,google.com\n2,example.org\n3,not a domain\n")


def test_download_tranco_targets_writes_only_valid_domains(monkeypatch, tmp_path):
    monkeypatch.setattr("scripts.download_tranco_targets.httpx.Client", FakeClient)
    output = tmp_path / "targets.txt"

    count = download_targets(2, output)

    assert count == 2
    assert output.read_text(encoding="utf-8").splitlines() == [
        "https://google.com",
        "https://example.org",
    ]


def test_download_tranco_targets_rejects_oversized_request(tmp_path):
    with pytest.raises(ValueError, match="1 and 10,000"):
        download_targets(10_001, tmp_path / "targets.txt")
