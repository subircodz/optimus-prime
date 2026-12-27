"""Basic URL policy and safe display helpers for the local monitoring prototype.

This is defence in depth, not a complete SSRF boundary. DNS is resolved for
validation and the HTTP library resolves the hostname again when connecting.
Do not expose this prototype as a public, multi-user URL-fetching service.
"""

import ipaddress
import socket


class TargetResolutionError(ValueError):
    """Raised when a hostname cannot currently be resolved safely."""

from urllib.parse import parse_qsl, urlencode, urlsplit, urlunsplit


def validate_target(url: str) -> None:
    """Validate an HTTP(S) target and reject non-public destinations.

    Raises:
        ValueError: If the URL is malformed, unsupported, or resolves to a
            non-public address.
    """

    try:
        parsed = urlsplit(url)
        scheme = parsed.scheme.lower()
        hostname = parsed.hostname
        port = parsed.port
    except ValueError as exc:
        raise ValueError("Target URL is malformed") from exc

    if scheme not in {"http", "https"}:
        raise ValueError("Only http:// and https:// targets are supported")
    if not hostname:
        raise ValueError("Target URL must include a hostname")
    if parsed.username is not None or parsed.password is not None:
        raise ValueError("Credentials in target URLs are not allowed")
    if hostname.lower() == "localhost" or hostname.lower().endswith(".localhost"):
        raise ValueError("Localhost targets are not allowed")
    if hostname.lower().endswith(".local"):
        raise ValueError("Local network hostnames are not allowed")

    try:
        address = ipaddress.ip_address(hostname)
    except ValueError:
        address = None

    if address is not None:
        if not address.is_global:
            raise ValueError("Private or reserved IP targets are not allowed")
        return

    service_port = port or (443 if scheme == "https" else 80)
    try:
        records = socket.getaddrinfo(
            hostname,
            service_port,
            type=socket.SOCK_STREAM,
        )
    except OSError as exc:
        raise TargetResolutionError("Target hostname could not be resolved") from exc

    addresses = {record[4][0] for record in records}
    if not addresses:
        raise TargetResolutionError("Target hostname did not resolve to an address")

    for value in addresses:
        try:
            address = ipaddress.ip_address(value)
        except ValueError as exc:
            raise ValueError("Target resolved to an invalid IP address") from exc
        if not address.is_global:
            raise ValueError("Target resolves to a private or reserved IP address")


def sanitize_url(url: str) -> str:
    """Remove URL credentials/fragments and redact query parameter values."""

    try:
        parsed = urlsplit(url)
        query_items = parse_qsl(parsed.query, keep_blank_values=True)
    except ValueError:
        return "[invalid URL]"

    safe_netloc = parsed.netloc.rsplit("@", 1)[-1]
    safe_query = urlencode([(key, "[REDACTED]") for key, _ in query_items])
    return urlunsplit(
        (parsed.scheme, safe_netloc, parsed.path, safe_query, "")
    )
