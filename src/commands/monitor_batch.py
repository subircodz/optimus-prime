"""Run a resumable batch of website checks through Optimus Prime."""

import argparse
import hashlib
import json
import sys
from concurrent.futures import FIRST_COMPLETED, ThreadPoolExecutor, wait
from collections import Counter
from dataclasses import replace
from pathlib import Path
from uuid import uuid4
from urllib.parse import urlsplit, urlunsplit

from src.autobots.bumblebee import Bumblebee
from src.autobots.ironhide import Ironhide
from src.autobots.jazz import Jazz
from src.autobots.jazz.browser import PlaywrightBrowserAdapter
from src.autobots.optimus import OptimusPrime
from src.autobots.ratchet import Ratchet
from src.core import speaker
from src.core.mission import Mission
from src.core.registry import AutobotRegistry
from src.models.observation import Observation
from src.models.browser_observation import BrowserObservation
from src.models.root_cause_assessment import RootCauseAssessment
from src.models.security_assessment import SecurityAssessment
from src.shared.target_validation import sanitize_url
from src.storage import EvidenceStore
from src.ui.layouts import mission_report, report
from src.reports.excel import write_batch_report
from src.ui.theme import Theme


def _draw_progress(stage: str, completed: int, total: int, color: str, frame: int) -> None:
    """Render an animated, evidence-driven terminal progress bar."""
    width = 28
    ratio = completed / total if total else 1.0
    filled = int(width * ratio)
    bar = "#" * filled + "-" * (width - filled)
    spinner = "|/-\\\\"[frame % 4]
    line = (
        f"{color}{spinner} {stage:<13} [{bar}] "
        f"{completed:>5}/{total:<5} {ratio:>6.1%}{Theme.RESET}"
    )
    if sys.stdout.isatty():
        print(f"\\r{line}", end="", flush=True)
    else:
        print(line)


def _execute_with_progress(
    optimus: OptimusPrime,
    missions: list[Mission],
    max_workers: int,
    stage: str,
    color: str,
) -> list[Mission]:
    """Execute specialist missions concurrently while animating real completions."""
    total = len(missions)
    if not total:
        return []

    results: list[Mission | None] = [None] * total
    completed = 0
    frame = 0
    last_reported = -1
    with ThreadPoolExecutor(
        max_workers=max_workers,
        thread_name_prefix=f"optimus-{stage.casefold()}",
    ) as executor:
        pending = {
            executor.submit(optimus.execute, mission): index
            for index, mission in enumerate(missions)
        }
        while pending:
            done, _ = wait(pending, timeout=0.12, return_when=FIRST_COMPLETED)
            frame += 1
            if not done:
                if sys.stdout.isatty():
                    _draw_progress(stage, completed, total, color, frame)
                continue
            for future in done:
                index = pending.pop(future)
                results[index] = future.result()
                completed += 1
            if sys.stdout.isatty():
                _draw_progress(stage, completed, total, color, frame)
            else:
                interval = max(1, total // 10)
                if completed == total or completed - last_reported >= interval:
                    _draw_progress(stage, completed, total, color, frame)
                    last_reported = completed

    if sys.stdout.isatty():
        print()
    return [result for result in results if result is not None]


def canonical_target(target: str) -> str:
    """Normalize scheme/host while preserving path and query semantics."""

    try:
        parsed = urlsplit(target.strip())
        port = parsed.port
    except ValueError:
        return target.strip()
    scheme = parsed.scheme.lower()
    hostname = (parsed.hostname or "").lower()
    if ":" in hostname and not hostname.startswith("["):
        hostname = f"[{hostname}]"
    default_port = (scheme == "http" and port == 80) or (
        scheme == "https" and port == 443
    )
    netloc = hostname if port is None or default_port else f"{hostname}:{port}"
    return urlunsplit((scheme, netloc, parsed.path or "/", parsed.query, ""))


def _read_targets(path: Path) -> list[str]:
    """Read one URL per line, ignoring blanks/comments and duplicate targets."""

    targets: list[str] = []
    seen: set[str] = set()
    for line in path.read_text(encoding="utf-8").splitlines():
        target = line.strip()
        if not target or target.startswith("#"):
            continue
        key = canonical_target(target)
        if key not in seen:
            seen.add(key)
            targets.append(target)
    return targets


def _build_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(
        prog="monitor-batch",
        description="Monitor one URL per line from a text file.",
    )
    parser.add_argument("file", type=Path, help="text file containing website URLs")
    parser.add_argument(
        "--workers",
        type=int,
        default=50,
        help="maximum concurrent checks (1-200; default: 50)",
    )
    parser.add_argument(
        "--retries",
        type=int,
        default=2,
        help="retries after the first attempt (0-5; default: 2)",
    )
    parser.add_argument(
        "--timeout",
        type=float,
        default=10.0,
        help="per-attempt HTTP timeout in seconds (default: 10)",
    )
    parser.add_argument(
        "--batch-id",
        help="stable ID for this logical batch; reuse it to resume/skip completed checks",
    )
    parser.add_argument(
        "--output",
        type=Path,
        help="Excel report path (default: optimus-batch-<batch-id>.xlsx)",
    )
    parser.add_argument(
        "--browser",
        action="store_true",
        help="ask Jazz to investigate failed targets in a real browser",
    )
    parser.add_argument(
        "--browser-limit",
        type=int,
        default=20,
        help="maximum failed targets Jazz investigates (default: 20)",
    )
    parser.add_argument(
        "--browser-workers",
        type=int,
        default=2,
        help="parallel Jazz browser sessions (1-5; default: 2)",
    )
    return parser


def execute(arguments: list[str]) -> bool:
    """Run a bounded, idempotent monitoring batch and persist its evidence."""

    try:
        options = _build_parser().parse_args(arguments)
    except SystemExit:
        return True

    if not 1 <= options.workers <= 200:
        speaker.optimus("--workers must be between 1 and 200.")
        return True
    if not 0 <= options.retries <= 5:
        speaker.optimus("--retries must be between 0 and 5.")
        return True
    if options.timeout <= 0:
        speaker.optimus("--timeout must be greater than zero.")
        return True
    if options.browser_limit < 1:
        speaker.optimus("--browser-limit must be at least 1.")
        return True
    if not 1 <= options.browser_workers <= 5:
        speaker.optimus("--browser-workers must be between 1 and 5.")
        return True
    if options.output is not None and options.output.suffix.casefold() != ".xlsx":
        speaker.optimus("--output must use the .xlsx extension.")
        return True
    if not options.file.is_file():
        speaker.optimus(f"Target file not found: {options.file}")
        return True

    try:
        targets = _read_targets(options.file)
    except (OSError, UnicodeError):
        speaker.optimus("I couldn't read the target file as UTF-8 text.")
        return True

    if not targets:
        speaker.optimus("The target file contains no website URLs.")
        return True

    canonical_targets = [canonical_target(target) for target in targets]
    batch_fingerprint = (
        "\n".join(sorted(canonical_targets))
        + f"|retries={options.retries}|timeout={options.timeout:.3f}"
    )
    batch_id = options.batch_id or hashlib.sha256(
        batch_fingerprint.encode("utf-8")
    ).hexdigest()[:20]
    estimated_waves = (len(targets) + options.workers - 1) // options.workers
    retry_delay_budget = sum(
        min(5.0, 0.25 * (2 ** attempt) + 0.25)
        for attempt in range(options.retries)
    )
    claim_lease_seconds = max(
        180,
        int(
            estimated_waves
            * ((options.retries + 1) * options.timeout + retry_delay_budget)
            * 1.5
            + 60
        ),
    )

    keys = {
        target: hashlib.sha256(
            f"optimus-http-v1:{batch_id}:{canonical_target(target)}".encode("utf-8")
        ).hexdigest()
        for target in targets
    }

    claimed: dict[str, str] = {}
    claim_tokens: dict[str, str] = {}
    completed: set[str] = set()
    results: list[Observation] = []
    skipped = 0
    already_running = 0

    speaker.optimus(
        f"Preparing {len(targets)} unique targets with at most "
        f"{options.workers} concurrent workers."
    )

    try:
        with EvidenceStore() as store:
            for target in targets:
                key = keys[target]
                existing = store.get_observation_by_idempotency_key(key)
                if existing is not None:
                    results.append(existing)
                    skipped += 1
                    continue

                claim_token = uuid4().hex
                if store.claim_check(
                    key,
                    claim_token,
                    lease_seconds=claim_lease_seconds,
                ):
                    claimed[key] = target
                    claim_tokens[key] = claim_token
                else:
                    existing = store.get_observation_by_idempotency_key(key)
                    if existing is not None:
                        results.append(existing)
                        skipped += 1
                    else:
                        already_running += 1

            if claimed:
                ironhide = Ironhide()
                with Bumblebee(
                    max_attempts=options.retries + 1,
                    timeout=options.timeout,
                    max_connections=options.workers,
                ) as bumblebee:
                    ratchet = Ratchet()
                    optimus = OptimusPrime(
                        AutobotRegistry([ironhide, bumblebee, ratchet])
                    )

                    speaker.ironhide("Checking every target before any HTTP or browser connection.")
                    security_missions = [
                        Mission(
                            name="Batch target safety assessment",
                            assigned_to="Ironhide",
                            target=target,
                        )
                        for target in claimed.values()
                    ]
                    security_results = _execute_with_progress(
                        optimus, security_missions, options.workers,
                        "IRONHIDE", Theme.IRONHIDE,
                    )

                    approved_targets: list[str] = []
                    observations_by_key: dict[str, Observation] = {}

                    for target, mission in zip(
                        claimed.values(),
                        security_results,
                        strict=True,
                    ):
                        assessment = SecurityAssessment.from_dict(
                            mission.result["security_assessment"]
                        )
                        key = keys[target]
                        if assessment.allowed:
                            approved_targets.append(target)
                        else:
                            observations_by_key[key] = Observation(
                                target=sanitize_url(target),
                                check_type="http",
                                outcome="failure",
                                observed_at=assessment.checked_at,
                                error_kind=(
                                    "dns_error"
                                    if assessment.rule_id == "TARGET-DNS-001"
                                    else "invalid_target"
                                ),
                                attempts=assessment.attempts,
                                retry_errors=assessment.retry_errors,
                                idempotency_key=key,
                            )

                    if approved_targets:
                        speaker.bumblebee(
                            f"Monitoring {len(approved_targets)} approved targets with bounded HTTPX concurrency."
                        )
                        http_missions = [
                            Mission(
                                name="Batch website availability",
                                assigned_to="Bumblebee",
                                target=target,
                            )
                            for target in approved_targets
                        ]
                        http_results = _execute_with_progress(
                            optimus, http_missions, options.workers,
                            "BUMBLEBEE", Theme.BUMBLEBEE,
                        )
                        for target, mission in zip(
                            approved_targets,
                            http_results,
                            strict=True,
                        ):
                            key = keys[target]
                            observations_by_key[key] = replace(
                                Observation.from_dict(mission.result),
                                idempotency_key=key,
                            )

                    speaker.ratchet("Classifying the final HTTP outcomes and preserving retry evidence.")
                    diagnosis_missions = [
                        Mission(
                            name="Batch technical diagnosis",
                            assigned_to="Ratchet",
                            target=observation.target,
                            result={"observation": observation.to_dict()},
                        )
                        for observation in observations_by_key.values()
                    ]
                    diagnosis_results = _execute_with_progress(
                        optimus, diagnosis_missions, options.workers,
                        "RATCHET", Theme.RATCHET,
                    )

                for (key, observation), diagnosis_mission in zip(
                    observations_by_key.items(),
                    diagnosis_results,
                    strict=True,
                ):
                    saved = store.save_observation(observation)
                    persisted = (
                        observation
                        if saved
                        else store.get_observation_by_idempotency_key(key)
                    )
                    if persisted is None:
                        raise RuntimeError("Observation persistence conflict")
                    from src.models.diagnostic import Diagnostic

                    diagnostic = Diagnostic.from_dict(
                        diagnosis_mission.result["diagnostic"]
                    )
                    if persisted.id != diagnostic.observation_id:
                        diagnostic = ratchet.diagnose(persisted)
                    store.save_diagnostic(diagnostic)
                    store.complete_check(key, claim_tokens[key], persisted.id)
                    completed.add(key)
                    results.append(persisted)

            for key in claimed:
                if key not in completed:
                    store.release_check(key)

    except Exception as exc:
        # Claims must be released after an interrupted run so it can resume now.
        try:
            with EvidenceStore() as cleanup_store:
                for key in claimed:
                    if key not in completed:
                        cleanup_store.release_check(key, claim_tokens[key])
        except Exception:
            pass
        # Do not leak exception messages, which can contain URLs or request data.
        speaker.optimus(
            f"The batch stopped safely ({type(exc).__name__}). "
            "Unfinished claims can be resumed using the same batch ID."
        )
        return True

    failed = [item for item in results if item.outcome == "failure"]
    successful = [item for item in results if item.outcome == "success"]
    failures_by_kind = Counter(item.error_kind or "unknown" for item in failed)

    mission_report("Optimus Prime Batch Monitoring Report")
    report({
        "Batch ID": batch_id,
        "Unique Targets": str(len(targets)),
        "Completed Results": str(len(results)),
        "Responding": str(len(successful)),
        "Failed After Retries": str(len(failed)),
        "Skipped (Already Completed)": str(skipped),
        "Skipped (Another Run Active)": str(already_running),
        "Concurrency": str(options.workers),
        "Maximum Attempts": str(options.retries + 1),
    })

    jazz_findings: dict[str, dict[str, str]] = {}
    if options.browser and failed:
        browser_targets = failed[: options.browser_limit]
        speaker.jazz(
            f"Investigating {len(browser_targets)} failed targets with "
            f"at most {options.browser_workers} browser sessions."
        )

        def investigate_one(observation: Observation) -> tuple[str, dict[str, str]]:
            try:
                jazz = Jazz(
                    browser_adapter=PlaywrightBrowserAdapter(
                        timeout_ms=max(1000, int(options.timeout * 1000))
                    )
                )
                coordinator = OptimusPrime(AutobotRegistry([Ironhide(), jazz]))
                gate_mission = coordinator.execute(
                    Mission(
                        name="Jazz browser target safety gate",
                        assigned_to="Ironhide",
                        target=observation.target,
                    )
                )
                gate = SecurityAssessment.from_dict(
                    gate_mission.result["security_assessment"]
                )
                if not gate.allowed:
                    return observation.id, {
                        "summary": f"Browser investigation blocked by Ironhide: {gate.rule_id}",
                        "status": "blocked",
                        "confidence": "high",
                        "evidence_ids": "",
                    }
                jazz_mission = coordinator.execute(
                    Mission(
                        name="Jazz browser root-cause investigation",
                        assigned_to="Jazz",
                        target=observation.target,
                        result={"http_observation": observation.to_dict()},
                    )
                )
                browser = BrowserObservation.from_dict(
                    jazz_mission.result["browser_observation"]
                )
                assessment = RootCauseAssessment.from_dict(
                    jazz_mission.result["root_cause_assessment"]
                )
                return observation.id, {
                    "summary": assessment.summary,
                    "status": assessment.status,
                    "confidence": assessment.confidence,
                    "evidence_ids": ", ".join(assessment.evidence_ids),
                    "category": assessment.category,
                    "browser_observation": str(browser.id),
                    "browser_observation_json": json.dumps(browser.to_dict()),
                    "assessment_json": json.dumps(assessment.to_dict()),
                }
            except Exception as exc:
                return observation.id, {
                    "summary": (
                        str(exc) if isinstance(exc, RuntimeError)
                        else f"Jazz could not complete browser inspection: {type(exc).__name__}"
                    ),
                    "status": "failed",
                    "confidence": "low",
                    "evidence_ids": "",
                }

        with ThreadPoolExecutor(
            max_workers=options.browser_workers,
            thread_name_prefix="jazz-browser",
        ) as executor:
            futures = [
                executor.submit(investigate_one, observation)
                for observation in browser_targets
            ]
            pending = {future: observation for future, observation in zip(futures, browser_targets, strict=True)}
            completed = 0
            frame = 0
            last_reported = -1
            total_browser = len(pending)
            while pending:
                done, _ = wait(pending, timeout=0.12, return_when=FIRST_COMPLETED)
                frame += 1
                if not done:
                    if sys.stdout.isatty():
                        _draw_progress("JAZZ", completed, total_browser, Theme.JAZZ, frame)
                    continue
                for future in done:
                    pending.pop(future)
                    observation_id, finding = future.result()
                    jazz_findings[observation_id] = finding
                    completed += 1
                if sys.stdout.isatty():
                    _draw_progress("JAZZ", completed, total_browser, Theme.JAZZ, frame)
                else:
                    interval = max(1, total_browser // 10)
                    if completed == total_browser or completed - last_reported >= interval:
                        _draw_progress("JAZZ", completed, total_browser, Theme.JAZZ, frame)
                        last_reported = completed
            if sys.stdout.isatty():
                print()

    jazz_evidence_path = ""
    if jazz_findings:
        evidence_records = []
        for observation_id, finding in jazz_findings.items():
            browser_json = finding.get("browser_observation_json")
            assessment_json = finding.get("assessment_json")
            if browser_json and assessment_json:
                evidence_records.append({
                    "http_observation_id": observation_id,
                    "browser_observation": json.loads(browser_json),
                    "root_cause_assessment": json.loads(assessment_json),
                })
        if evidence_records:
            try:
                evidence_dir = Path("reports")
                evidence_dir.mkdir(exist_ok=True)
                evidence_file = evidence_dir / f"jazz-batch-{batch_id}.json"
                evidence_file.write_text(
                    json.dumps(
                        {"batch_id": batch_id, "investigations": evidence_records},
                        indent=2,
                    ),
                    encoding="utf-8",
                )
                jazz_evidence_path = str(evidence_file)
                for finding in jazz_findings.values():
                    finding["evidence_file"] = jazz_evidence_path
            except OSError:
                speaker.jazz("Browser findings were collected, but the JSON evidence file could not be saved.")

    output_path = options.output or Path(f"optimus-batch-{batch_id}.xlsx")
    try:
        write_batch_report(output_path, results, jazz_findings)
        report({"Excel Report": str(output_path)})
    except (OSError, ValueError):
        speaker.optimus(
            "The batch evidence is saved, but the Excel report could not be written."
        )

    if failures_by_kind:
        print()
        print("Failure Categories")
        for category, count in failures_by_kind.most_common():
            report({category: str(count)})

        print()
        print("Failed Targets (first 50)")
        for observation in failed[:50]:
            retry_text = ", ".join(observation.retry_errors) or "none"
            print(
                f"\033[91m✖ {observation.target} | "
                f"{observation.error_kind or 'unknown'} | "
                f"attempts={observation.attempts} | "
                f"HTTP={observation.status_code or 'no response'}\033[0m"
            )
            report({
                "Target": observation.target,
                "Final Error": observation.error_kind or "unknown",
                "Attempts": str(observation.attempts),
                "Earlier Failures": retry_text,
                "HTTP": str(observation.status_code or "no response"),
            })

    speaker.optimus(
        "Batch complete. Every finished result and diagnosis is stored locally."
    )
    return True
