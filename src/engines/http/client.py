"""
Optimus Prime
HTTP Client

Provides a reusable HTTP client for all engines.

This module contains no business logic.
It only performs HTTP communication.
"""

from typing import Any

import requests


class HttpClient:
    """
    Simple HTTP client.

    Future versions may replace this implementation
    with an async client without affecting the
    rest of the platform.
    """

    DEFAULT_TIMEOUT = 10

    def get(
        self,
        url: str,
        **kwargs: Any
    ) -> requests.Response:

        timeout = kwargs.pop(
            "timeout",
            self.DEFAULT_TIMEOUT
        )

        return requests.get(
            url,
            timeout=timeout,
            **kwargs
        )