"""Pooled HTTPX transport shared by Bumblebee's bounded worker pool."""

from typing import Any

import httpx


class HttpClient:
    """Thread-safe synchronous HTTPX client with bounded connection pooling."""

    DEFAULT_TIMEOUT = 10.0
    DEFAULT_MAX_CONNECTIONS = 50

    def __init__(
        self,
        timeout: float = DEFAULT_TIMEOUT,
        max_connections: int = DEFAULT_MAX_CONNECTIONS,
    ) -> None:
        if timeout <= 0:
            raise ValueError("timeout must be positive")
        if max_connections < 1:
            raise ValueError("max_connections must be at least 1")

        limits = httpx.Limits(
            max_connections=max_connections,
            max_keepalive_connections=max_connections,
        )
        self._client = httpx.Client(
            timeout=timeout,
            limits=limits,
            trust_env=False,
            follow_redirects=False,
        )

    def get(self, url: str, **kwargs: Any) -> httpx.Response:
        """Send a streaming GET request without eagerly reading its body."""

        timeout = kwargs.pop("timeout", self.DEFAULT_TIMEOUT)
        allow_redirects = kwargs.pop("allow_redirects", False)
        kwargs.pop("stream", None)
        request = self._client.build_request(
            "GET",
            url,
            timeout=timeout,
            **kwargs,
        )
        return self._client.send(
            request,
            stream=True,
            follow_redirects=allow_redirects,
        )

    def close(self) -> None:
        """Close pooled connections owned by this client."""

        self._client.close()
