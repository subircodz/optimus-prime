from datetime import datetime, timezone

import pytest

from src.autobots.jazz import Jazz
from src.core.mission import Mission
from src.models.browser_observation import BrowserObservation, BrowserRequestFailure
from src.models.observation import Observation


def make_browser(**overrides):
    values = {
        "target": "https://example.com",
        "observed_at": datetime(2026, 1, 1, tzinfo=timezone.utc),
        "navigation_outcome": "success",
    }
    values.update(overrides)
    return BrowserObservation(**values)


def make_http(outcome="success"):
    return Observation(
        target="https://example.com",
        check_type="http",
        outcome=outcome,
        observed_at=datetime(2026, 1, 1, tzinfo=timezone.utc),
        status_code=200 if outcome == "success" else None,
        error_kind=None if outcome == "success" else "connect_error",
    )


def test_jazz_identifies_missing_frontend_asset_from_404_evidence():
    browser = make_browser(
        failed_requests=(
            BrowserRequestFailure(
                url="https://example.com/assets/app.js",
                method="GET",
                resource_type="script",
                status_code=404,
            ),
        ),
    )

    assessment = Jazz().diagnose(browser)

    assert assessment.category == "missing_frontend_asset"
    assert assessment.status == "evidence_backed"
    assert assessment.confidence == "high"
    assert browser.id in assessment.evidence_ids


def test_jazz_identifies_failing_api_but_does_not_claim_backend_root_cause():
    browser = make_browser(
        failed_requests=(
            BrowserRequestFailure(
                url="https://example.com/api/orders",
                method="GET",
                resource_type="fetch",
                status_code=503,
            ),
        ),
    )

    assessment = Jazz().diagnose(browser)

    assert assessment.category == "api_dependency_failure"
    assert assessment.status == "probable"
    assert "cannot be established from browser evidence alone" in assessment.summary


def test_jazz_links_uncaught_exception_to_failed_user_assertion():
    browser = make_browser(
        page_exception_categories=("TypeError",),
        failed_assertions=("checkout-button-visible",),
    )

    assessment = Jazz().diagnose(browser)

    assert assessment.category == "frontend_runtime_exception"
    assert assessment.status == "evidence_backed"
    assert assessment.confidence == "high"


def test_jazz_uses_http_success_to_narrow_browser_navigation_failure():
    browser = make_browser(
        navigation_outcome="failure",
        navigation_error_category="navigation_timeout",
    )
    http = make_http()

    assessment = Jazz().diagnose(browser, http)

    assert assessment.category == "browser_navigation_failure"
    assert assessment.status == "probable"
    assert http.id in assessment.evidence_ids


def test_jazz_does_not_invent_a_cause_for_unexplained_navigation_failure():
    browser = make_browser(
        navigation_outcome="failure",
        navigation_error_category="connection_error",
    )

    assessment = Jazz().diagnose(browser)

    assert assessment.status == "unknown"
    assert assessment.confidence == "low"


def test_jazz_reports_no_browser_failure_without_claiming_total_health():
    assessment = Jazz().diagnose(make_browser())

    assert assessment.category == "no_browser_failure_observed"
    assert "does not prove every application feature" in assessment.summary


def test_jazz_execute_requires_browser_evidence_and_returns_assessment():
    browser = make_browser(
        failed_requests=(
            BrowserRequestFailure(
                url="https://example.com/assets/site.css",
                method="GET",
                resource_type="stylesheet",
                status_code=404,
            ),
        ),
    )
    mission = Mission(
        name="Browser RCA",
        assigned_to="Jazz",
        target=browser.target,
        result={"browser_observation": browser.to_dict()},
    )

    result = Jazz().execute(mission)

    assert result.status == "Completed"
    assert (
        result.result["root_cause_assessment"]["category"]
        == "missing_frontend_asset"
    )


def test_jazz_execute_collects_browser_evidence_when_not_supplied():
    browser = make_browser(navigation_outcome="failure", navigation_error_category="navigation_timeout")

    class FakeAdapter:
        def inspect(self, target):
            assert target == browser.target
            return browser

    mission = Mission(
        name="Browser RCA",
        assigned_to="Jazz",
        target=browser.target,
    )

    result = Jazz(browser_adapter=FakeAdapter()).execute(mission)

    assert result.status == "Completed"
    assert result.result["browser_observation"]["id"] == browser.id
    assert "root_cause_assessment" in result.result


def test_browser_observation_round_trips_serialization():
    original = make_browser(
        console_error_categories=("resource_load_failed",),
        failed_requests=(
            BrowserRequestFailure(
                url="https://example.com/app.js",
                method="GET",
                resource_type="script",
                status_code=404,
            ),
        ),
    )

    assert BrowserObservation.from_dict(original.to_dict()) == original
