"""Jazz: evidence-based diagnosis of browser-visible website failures."""

from datetime import datetime, timezone
from typing import Mapping

from src.autobots.base import Autobot
from src.autobots.jazz.browser import PlaywrightBrowserAdapter
from src.core.mission import Mission
from src.models.browser_observation import BrowserObservation
from src.models.observation import Observation
from src.models.root_cause_assessment import RootCauseAssessment


class Jazz(Autobot):
    """Interpret browser telemetry and produce qualified RCA assessments."""

    name = "Jazz"

    def __init__(self, browser_adapter: PlaywrightBrowserAdapter | None = None) -> None:
        self._browser_adapter = browser_adapter or PlaywrightBrowserAdapter()

    def inspect(self, target: str) -> BrowserObservation:
        """Collect real browser evidence for one target."""

        return self._browser_adapter.inspect(target)

    def investigate(
        self,
        target: str,
        http: Observation | None = None,
    ) -> tuple[BrowserObservation, RootCauseAssessment]:
        """Run a browser inspection and produce its evidence-linked RCA."""

        browser = self.inspect(target)
        return browser, self.diagnose(browser, http)

    def diagnose(
        self,
        browser: BrowserObservation,
        http: Observation | None = None,
    ) -> RootCauseAssessment:
        """Apply deterministic rules to browser evidence and optional HTTP evidence."""

        evidence_ids = [browser.id]
        if http is not None:
            evidence_ids.append(http.id)

        failed_requests = browser.failed_requests

        certificate_failure = (
            browser.navigation_error_category in {
                "tls_error",
                "certificate_error",
                "certificate_invalid",
            }
            or any(
                item.error_category in {
                    "tls_error",
                    "certificate_error",
                    "certificate_invalid",
                }
                for item in failed_requests
            )
        )
        if certificate_failure:
            return RootCauseAssessment(
                browser_observation_id=browser.id,
                category="tls_certificate_failure",
                status="evidence_backed",
                confidence="high",
                summary=(
                    "The browser recorded a TLS certificate validation failure. "
                    "The observed connection is not trusted; the evidence does not "
                    "yet distinguish origin misconfiguration from interception."
                ),
                evidence_ids=tuple(evidence_ids),
                alternatives=(
                    "Expired or misconfigured origin certificate",
                    "Incomplete certificate chain",
                    "Local or network TLS interception",
                ),
            )

        missing_assets = [
            item
            for item in failed_requests
            if item.status_code == 404
            and item.resource_type.casefold() in {"script", "stylesheet"}
        ]
        if missing_assets:
            return RootCauseAssessment(
                browser_observation_id=browser.id,
                category="missing_frontend_asset",
                status="evidence_backed",
                confidence="high",
                summary=(
                    f"The browser received HTTP 404 for {len(missing_assets)} "
                    "JavaScript or stylesheet asset(s). This is direct evidence "
                    "of missing frontend resources and may explain broken rendering."
                ),
                evidence_ids=tuple(evidence_ids),
                alternatives=(
                    "Incorrect asset base path",
                    "Incomplete or inconsistent deployment",
                    "Stale cached HTML referencing removed assets",
                ),
            )

        api_failures = [
            item
            for item in failed_requests
            if item.status_code is not None
            and item.status_code >= 500
            and item.resource_type.casefold() in {"fetch", "xhr"}
        ]
        if api_failures:
            statuses = sorted({item.status_code for item in api_failures})
            return RootCauseAssessment(
                browser_observation_id=browser.id,
                category="api_dependency_failure",
                status="probable",
                confidence="medium",
                summary=(
                    "The page made API requests that returned server errors "
                    f"({', '.join(str(value) for value in statuses)}). The failing "
                    "API dependency is identified, but its internal backend cause "
                    "cannot be established from browser evidence alone."
                ),
                evidence_ids=tuple(evidence_ids),
                alternatives=(
                    "API application exception",
                    "Unavailable upstream service",
                    "Temporary server overload or deployment issue",
                ),
            )

        if browser.page_exception_categories:
            status = (
                "evidence_backed"
                if browser.failed_assertions
                else "probable"
            )
            confidence = "high" if browser.failed_assertions else "medium"
            return RootCauseAssessment(
                browser_observation_id=browser.id,
                category="frontend_runtime_exception",
                status=status,
                confidence=confidence,
                summary=(
                    "The browser recorded uncaught JavaScript page exceptions"
                    + (
                        " alongside failed user-visible assertions."
                        if browser.failed_assertions
                        else ". The effect on the user journey is not yet confirmed."
                    )
                ),
                evidence_ids=tuple(evidence_ids),
                alternatives=(
                    "Frontend code defect",
                    "Incompatible or missing browser resource",
                    "Unexpected API response shape",
                ),
            )

        if browser.document_status is not None and browser.document_status >= 500:
            return RootCauseAssessment(
                browser_observation_id=browser.id,
                category="document_server_error",
                status="probable",
                confidence="medium",
                summary=(
                    f"The main document returned HTTP {browser.document_status}. "
                    "The server-side failure is observed, but its underlying cause "
                    "requires origin or application telemetry."
                ),
                evidence_ids=tuple(evidence_ids),
                alternatives=(
                    "Application server exception",
                    "Upstream dependency failure",
                    "Temporary overload or deployment problem",
                ),
            )

        if browser.document_status is not None and browser.document_status >= 400:
            return RootCauseAssessment(
                browser_observation_id=browser.id,
                category="document_http_error",
                status="probable",
                confidence="medium",
                summary=(
                    f"The main document returned HTTP {browser.document_status}. "
                    "The browser confirms the response, but application logs are "
                    "needed to establish the underlying server-side cause."
                ),
                evidence_ids=tuple(evidence_ids),
                alternatives=(
                    "Missing or protected route",
                    "Application or upstream service error",
                    "Deployment or routing configuration issue",
                ),
            )

        if browser.navigation_outcome == "failure":
            if http is not None and http.outcome == "success":
                return RootCauseAssessment(
                    browser_observation_id=browser.id,
                    category="browser_navigation_failure",
                    status="probable",
                    confidence="medium",
                    summary=(
                        "Bumblebee's HTTP check succeeded, but Jazz's browser "
                        "navigation failed. Investigate browser-only redirects, "
                        "JavaScript execution, required resources and page lifecycle."
                    ),
                    evidence_ids=tuple(evidence_ids),
                    alternatives=(
                        "Browser-only resource failure",
                        "Client-side navigation or rendering hang",
                        "Automation/browser compatibility issue",
                    ),
                )

            return RootCauseAssessment(
                browser_observation_id=browser.id,
                category=browser.navigation_error_category or "navigation_failure",
                status="unknown",
                confidence="low",
                summary=(
                    "Browser navigation failed, but the collected evidence is "
                    "insufficient to identify why. More network or origin telemetry "
                    "is required."
                ),
                evidence_ids=tuple(evidence_ids),
                alternatives=(
                    "DNS or connection failure",
                    "TLS validation problem",
                    "Origin timeout or browser-specific failure",
                ),
            )

        if browser.failed_assertions:
            return RootCauseAssessment(
                browser_observation_id=browser.id,
                category="user_visible_assertion_failure",
                status="probable",
                confidence="medium",
                summary=(
                    "The page loaded, but one or more configured user-visible "
                    "assertions failed. The application may be degraded even though "
                    "the HTTP endpoint is responding."
                ),
                evidence_ids=tuple(evidence_ids),
                alternatives=(
                    "Expected content changed",
                    "Client-side rendering delay",
                    "Feature or dependency unavailable",
                ),
            )

        if browser.console_error_categories:
            return RootCauseAssessment(
                browser_observation_id=browser.id,
                category="browser_console_errors",
                status="unknown",
                confidence="low",
                summary=(
                    "The browser recorded console errors, but no failed assertion "
                    "or uncaught page exception links them to a user-visible outage."
                ),
                evidence_ids=tuple(evidence_ids),
                alternatives=(
                    "Non-critical third-party script error",
                    "Browser extension or policy interference",
                    "Application warning unrelated to the monitored journey",
                ),
            )

        return RootCauseAssessment(
            browser_observation_id=browser.id,
            category="no_browser_failure_observed",
            status="evidence_backed",
            confidence="high",
            summary=(
                "The recorded browser journey completed without a classified "
                "browser-visible failure. This does not prove every application "
                "feature or backend dependency is healthy."
            ),
            evidence_ids=tuple(evidence_ids),
        )

    def execute(self, mission: Mission) -> Mission:
        """Read browser evidence and return a structured root-cause assessment."""

        raw_browser = mission.result.get("browser_observation")
        browser = (
            BrowserObservation.from_dict(raw_browser)
            if isinstance(raw_browser, Mapping)
            else self.inspect(mission.target)
        )
        raw_http = mission.result.get("http_observation")
        http = (
            Observation.from_dict(raw_http)
            if isinstance(raw_http, Mapping)
            else None
        )
        assessment = self.diagnose(browser, http)

        mission.result = {
            "browser_observation": browser.to_dict(),
            "root_cause_assessment": assessment.to_dict(),
        }
        mission.status = "Completed"
        mission.completed_at = datetime.now(timezone.utc)
        return mission
