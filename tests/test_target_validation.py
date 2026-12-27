import socket

import pytest

from src.shared.target_validation import (
    TargetResolutionError,
    sanitize_url,
    validate_target,
)


def test_rejects_unsupported_scheme():
    with pytest.raises(ValueError, match="Only http"):
        validate_target("file:///etc/passwd")


@pytest.mark.parametrize(
    "url",
    [
        "http://localhost",
        "http://service.local",
        "http://127.0.0.1",
        "http://192.168.1.10",
        "http://[::1]",
        "https://user:password@example.com",
    ],
)
def test_rejects_local_private_or_credentialed_targets(url):
    with pytest.raises(ValueError):
        validate_target(url)


def test_rejects_hostname_that_resolves_to_private_address(monkeypatch):
    monkeypatch.setattr(
        socket,
        "getaddrinfo",
        lambda *args, **kwargs: [
            (socket.AF_INET, socket.SOCK_STREAM, 6, "", ("10.0.0.5", 443))
        ],
    )

    with pytest.raises(ValueError, match="private or reserved"):
        validate_target("https://example.test")


def test_accepts_hostname_resolving_to_public_address(monkeypatch):
    monkeypatch.setattr(
        socket,
        "getaddrinfo",
        lambda *args, **kwargs: [
            (socket.AF_INET, socket.SOCK_STREAM, 6, "", ("93.184.216.34", 443))
        ],
    )

    validate_target("https://example.com")


def test_sanitize_url_redacts_query_values_and_credentials():
    value = sanitize_url("https://alice:secret@example.com/check?token=secret&mode=full#frag")

    assert value == "https://example.com/check?token=%5BREDACTED%5D&mode=%5BREDACTED%5D"
    assert "secret" not in value


def test_dns_lookup_failure_has_a_retryable_resolution_error(monkeypatch):
    def fail_dns(*args, **kwargs):
        raise socket.gaierror("temporary DNS failure")

    monkeypatch.setattr(socket, "getaddrinfo", fail_dns)

    with pytest.raises(TargetResolutionError):
        validate_target("https://example.test")
