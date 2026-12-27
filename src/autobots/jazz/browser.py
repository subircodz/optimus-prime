"""Jazz browser adapter using Playwright with per-request target checks."""

from collections.abc import Callable
from datetime import datetime, timezone
from typing import Any

from src.models.browser_observation import BrowserObservation, BrowserRequestFailure
from src.shared.target_validation import sanitize_url, validate_target


def _error_category(message: str) -> str:
    """Reduce browser transport text to a stable, non-sensitive category."""

    value = message.casefold()
    if "cert" in value or "ssl" in value or "tls" in value:
        return "tls_error"
    if "name_not_resolved" in value or "name resolution" in value:
        return "dns_error"
    if "timed_out" in value or "timeout" in value:
        return "timeout"
    if "connection" in value or "refused" in value:
        return "connection_error"
    return "request_failed"


class PlaywrightBrowserAdapter:
    """Collect browser evidence without storing page bodies or console text."""

    def __init__(
        self,
        timeout_ms: int = 15000,
        settle_ms: int = 1000,
        target_validator: Callable[[str], None] = validate_target,
    ) -> None:
        if timeout_ms < 1000:
            raise ValueError("timeout_ms must be at least 1000")
        if settle_ms < 0 or settle_ms > 5000:
            raise ValueError("settle_ms must be between 0 and 5000")
        self.timeout_ms = timeout_ms
        self.settle_ms = settle_ms
        self._target_validator = target_validator

    def inspect(self, target: str) -> BrowserObservation:
        """Visit one approved target and collect sanitized network and JS evidence."""

        try:
            from playwright.sync_api import TimeoutError as PlaywrightTimeoutError
            from playwright.sync_api import sync_playwright
        except ImportError as exc:
            raise RuntimeError(
                "Jazz browser support is optional. Install with "
                "'python -m pip install -e .[browser]' and run "
                "'python -m playwright install chromium'."
            ) from exc

        self._target_validator(target)
        observed_at = datetime.now(timezone.utc)
        failures: dict[tuple[str, str, int | None, str | None], BrowserRequestFailure] = {}
        console_categories: set[str] = set()
        exception_categories: set[str] = set()
        document_status: int | None = None
        navigation_error: str | None = None
        navigation_outcome = "success"

        with sync_playwright() as playwright:
            browser = playwright.chromium.launch(
                headless=True,
                args=[
                    "--no-proxy-server",
                    "--disable-background-networking",
                    "--disable-component-update",
                ],
            )
            try:
                context = browser.new_context(
                    accept_downloads=False,
                    service_workers="block",
                    ignore_https_errors=False,
                )
                page = context.new_page()
                page.set_default_navigation_timeout(self.timeout_ms)
                page.set_default_timeout(self.timeout_ms)

                def guard_request(route: Any) -> None:
                    request_url = route.request.url
                    if request_url.startswith(("data:", "blob:", "about:")):
                        route.continue_()
                        return
                    if not request_url.startswith(("http://", "https://")):
                        route.abort("blockedbyclient")
                        return
                    try:
                        self._target_validator(request_url)
                    except ValueError:
                        route.abort("blockedbyclient")
                        safe_url = sanitize_url(request_url)
                        item = BrowserRequestFailure(
                            url=safe_url,
                            method=route.request.method,
                            resource_type=route.request.resource_type,
                            error_category="blocked_by_security_policy",
                        )
                        failures[(safe_url, item.resource_type, None, item.error_category)] = item
                        return
                    route.continue_()

                context.route("**/*", guard_request)
                if hasattr(context, "route_web_socket"):
                    context.route_web_socket("**/*", lambda socket_route: socket_route.close())

                def on_console(message: Any) -> None:
                    if message.type == "error":
                        console_categories.add("console_error")

                def on_page_error(error: Any) -> None:
                    exception_categories.add(type(error).__name__)

                def on_request_failed(request: Any) -> None:
                    error_text = request.failure or "request failed"
                    category = _error_category(error_text)
                    safe_url = sanitize_url(request.url)
                    item = BrowserRequestFailure(
                        url=safe_url,
                        method=request.method,
                        resource_type=request.resource_type,
                        error_category=category,
                    )
                    failures[(safe_url, item.resource_type, None, category)] = item

                def on_response(response: Any) -> None:
                    nonlocal document_status
                    request = response.request
                    if request.is_navigation_request() and response.frame == page.main_frame:
                        document_status = response.status
                    if response.status >= 400:
                        safe_url = sanitize_url(response.url)
                        item = BrowserRequestFailure(
                            url=safe_url,
                            method=request.method,
                            resource_type=request.resource_type,
                            status_code=response.status,
                        )
                        failures[(safe_url, item.resource_type, response.status, None)] = item

                page.on("console", on_console)
                page.on("pageerror", on_page_error)
                page.on("requestfailed", on_request_failed)
                page.on("response", on_response)

                try:
                    response = page.goto(
                        target,
                        wait_until="domcontentloaded",
                        timeout=self.timeout_ms,
                    )
                    if response is not None:
                        document_status = response.status
                    if self.settle_ms:
                        page.wait_for_timeout(self.settle_ms)
                except PlaywrightTimeoutError:
                    navigation_outcome = "failure"
                    navigation_error = "navigation_timeout"
                except Exception as exc:
                    navigation_outcome = "failure"
                    navigation_error = _error_category(str(exc))

                return BrowserObservation(
                    target=sanitize_url(target),
                    observed_at=observed_at,
                    navigation_outcome=navigation_outcome,
                    document_status=document_status,
                    navigation_error_category=navigation_error,
                    console_error_categories=tuple(sorted(console_categories)),
                    page_exception_categories=tuple(sorted(exception_categories)),
                    failed_requests=tuple(failures.values()),
                    browser_version=browser.version,
                )
            finally:
                browser.close()
