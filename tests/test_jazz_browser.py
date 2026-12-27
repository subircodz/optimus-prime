from datetime import datetime, timezone

from src.autobots.jazz import Jazz
from src.autobots.jazz.browser import _error_category
from src.models.browser_observation import BrowserObservation


class FakeBrowserAdapter:
    def __init__(self, observation):
        self.observation = observation
        self.targets = []

    def inspect(self, target):
        self.targets.append(target)
        return self.observation


def test_jazz_investigate_uses_browser_adapter_and_returns_rca():
    browser = BrowserObservation(
        target="https://example.com",
        observed_at=datetime.now(timezone.utc),
        navigation_outcome="failure",
        navigation_error_category="navigation_timeout",
    )
    adapter = FakeBrowserAdapter(browser)
    specialist = Jazz(browser_adapter=adapter)

    observed, assessment = specialist.investigate("https://example.com")

    assert observed is browser
    assert adapter.targets == ["https://example.com"]
    assert assessment.category == "navigation_failure"
    assert assessment.status == "unknown"


def test_browser_error_text_is_reduced_to_safe_categories():
    assert _error_category("net::ERR_CERT_AUTHORITY_INVALID") == "tls_error"
    assert _error_category("net::ERR_NAME_NOT_RESOLVED") == "dns_error"
    assert _error_category("net::ERR_TIMED_OUT") == "timeout"
    assert _error_category("net::ERR_CONNECTION_REFUSED") == "connection_error"
