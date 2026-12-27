"""Reusable synchronous HTTP transport for monitoring engines."""

from typing import Any

import requests


class HttpClient:
    """Small HTTP transport with explicit lifecycle and no ambient proxy config."""

    DEFAULT_TIMEOUT = 10

    def __init__(self) -> None:
        self._session = requests.Session()
        # Do not silently route checks through HTTP(S)_PROXY environment values.
        self._session.trust_env = False

    def get(self, url: str, **kwargs: Any) -> requests.Response:
        """Send an HTTP GET request using the configured session."""

        timeout = kwargs.pop("timeout", self.DEFAULT_TIMEOUT)
        return self._session.get(url, timeout=timeout, **kwargs)

    def close(self) -> None:
        """Close pooled connections owned by this client."""

        self._session.close()
