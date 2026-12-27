"""Run Jazz's live browser investigation on a single target."""

import argparse
import json
from datetime import datetime, timezone
from pathlib import Path

from src.autobots.ironhide import Ironhide
from src.autobots.jazz import Jazz
from src.autobots.jazz.browser import PlaywrightBrowserAdapter
from src.core import speaker
from src.ui.icons import Icons
from src.ui.theme import Theme


def execute(arguments: list[str]) -> bool:
    """Validate, inspect and report browser evidence for one website."""

    parser = argparse.ArgumentParser(prog="investigate")
    parser.add_argument("url", help="website URL to inspect")
    parser.add_argument("--timeout", type=int, default=15000, help="navigation timeout in milliseconds")
    try:
        options = parser.parse_args(arguments)
    except SystemExit:
        return True

    security = Ironhide().inspect(options.url)
    print(f"{Theme.IRONHIDE}{Icons.IRONHIDE} Ironhide: {security.summary}{Theme.RESET}")
    if not security.allowed:
        print(f"{Theme.ERROR}Blocked by {security.rule_id}. Jazz will not open this target.{Theme.RESET}")
        return True

    try:
        jazz = Jazz(
            browser_adapter=PlaywrightBrowserAdapter(timeout_ms=options.timeout)
        )
        browser, assessment = jazz.investigate(options.url)
    except RuntimeError as exc:
        print(f"{Theme.ERROR}{Icons.ERROR} Jazz unavailable: {exc}{Theme.RESET}")
        return True
    except Exception as exc:
        print(f"{Theme.ERROR}{Icons.ERROR} Jazz investigation failed: {type(exc).__name__}{Theme.RESET}")
        return True

    color = Theme.SUCCESS if assessment.status == "evidence_backed" else (
        Theme.WARNING if assessment.status == "probable" else Theme.INFO
    )
    print()
    print(f"{Theme.BRIGHT}{Theme.JAZZ}{Icons.JAZZ} Jazz Browser Investigation{Theme.RESET}")
    print(f"Target             : {browser.target}")
    print(f"Navigation         : {browser.navigation_outcome}")
    print(f"Document HTTP      : {browser.document_status or 'No response'}")
    print(f"Failed requests    : {len(browser.failed_requests)}")
    print(f"JavaScript errors  : {len(browser.page_exception_categories)}")
    print(f"Console errors     : {len(browser.console_error_categories)}")
    print()
    print(f"{color}RCA Category       : {assessment.category}{Theme.RESET}")
    print(f"{color}Assessment         : {assessment.status}{Theme.RESET}")
    print(f"{color}Confidence         : {assessment.confidence}{Theme.RESET}")
    print(f"Finding            : {assessment.summary}")
    if assessment.alternatives:
        print("Alternative causes : " + "; ".join(assessment.alternatives))
    for item in browser.failed_requests[:30]:
        print(
            f"{Theme.ERROR}{Icons.ERROR} {item.method} {item.resource_type} "
            f"{item.status_code or item.error_category or 'failed'} {item.url}{Theme.RESET}"
        )

    report_dir = Path("reports")
    report_dir.mkdir(exist_ok=True)
    stamp = datetime.now(timezone.utc).strftime("%Y%m%dT%H%M%SZ")
    report_path = report_dir / f"jazz-investigation-{stamp}.json"
    report_path.write_text(
        json.dumps(
            {
                "browser_observation": browser.to_dict(),
                "root_cause_assessment": assessment.to_dict(),
            },
            indent=2,
        ),
        encoding="utf-8",
    )
    print()
    speaker.jazz(f"Investigation evidence saved to {report_path}")
    return True
