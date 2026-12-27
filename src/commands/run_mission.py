"""One-command autonomous website monitoring mission.

Optimus delegates HTTP checks, then commands Prowl, Perceptor and Wheeljack.
Nemotron receives only a redacted aggregate summary when configured locally.
"""

import argparse
import importlib.util
import json
import os
from collections import Counter
from datetime import datetime, timezone
from pathlib import Path
from urllib.parse import urlsplit

from dotenv import load_dotenv

from src.autobots.optimus import OptimusPrime
from src.autobots.perceptor import Perceptor
from src.autobots.prowl import Prowl
from src.autobots.wheeljack import Wheeljack
from src.commands import monitor_batch
from src.core import speaker
from src.core.mission import Mission
from src.core.registry import AutobotRegistry
from src.engines.intelligence.nemotron import NemotronClient, NemotronError
from src.models.observation import Observation
from src.storage import EvidenceStore
from src.ui.icons import Icons
from src.ui.layouts import mission_report, report
from src.ui.theme import Theme


def _parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(
        prog="run",
        description="Let Optimus command the complete website-monitoring mission.",
    )
    parser.add_argument("file", type=Path, help="UTF-8 file with one URL per line")
    parser.add_argument("--workers", type=int, default=20, help="HTTP workers (1-200)")
    parser.add_argument("--retries", type=int, default=2, help="retries per target (0-5)")
    parser.add_argument("--timeout", type=float, default=10.0, help="per-attempt timeout in seconds")
    parser.add_argument("--browser-limit", type=int, default=20, help="maximum failed targets Jazz investigates")
    parser.add_argument("--no-browser", action="store_true", help="skip Jazz browser inspection")
    parser.add_argument("--no-ai", action="store_true", help="skip optional Nemotron review")
    parser.add_argument("--output", type=Path, default=Path("reports/optimus-final-report.json"), help="final JSON report path")
    return parser


def _host(target: str) -> str:
    try:
        return (urlsplit(target).hostname or "invalid-target").lower()
    except ValueError:
        return "invalid-target"


def _safe_evidence(observations: list[Observation]) -> list[dict[str, object]]:
    """Keep operational fields and hostnames; discard paths and query data."""
    return [
        {
            "observation_id": item.id,
            "host": _host(item.target),
            "outcome": item.outcome,
            "http_status": item.status_code,
            "error_kind": item.error_kind,
            "duration_ms": item.duration_ms,
            "attempts": item.attempts,
            "retry_errors": list(item.retry_errors),
            "observed_at": item.observed_at.astimezone(timezone.utc).isoformat(),
        }
        for item in observations
    ]


def _redact_metrics(metrics: dict[str, object]) -> dict[str, object]:
    """Remove URL paths and query strings from Perceptor anomaly records."""
    redacted = dict(metrics)
    anomalies = metrics.get("latency_anomalies", [])
    if isinstance(anomalies, list):
        redacted["latency_anomalies"] = [
            {**item, "target": _host(str(item.get("target", "")))}
            for item in anomalies if isinstance(item, dict)
        ]
    return redacted


def _safe_incidents(incidents: list[dict[str, object]]) -> list[dict[str, object]]:
    """Redact URL paths from incident timelines before any external AI review."""
    safe: list[dict[str, object]] = []
    for incident in incidents:
        item = dict(incident)
        item["affected_targets"] = [
            _host(str(target)) for target in incident.get("affected_targets", [])
        ]
        timeline = incident.get("timeline", [])
        if isinstance(timeline, list):
            item["timeline"] = [
                {**event, "target": _host(str(event.get("target", "")))}
                for event in timeline if isinstance(event, dict)
            ]
        safe.append(item)
    return safe


def execute(arguments: list[str]) -> bool:
    """Run one complete mission and produce a consolidated final report."""
    try:
        options = _parser().parse_args(arguments)
    except SystemExit:
        return True

    if not options.file.is_file():
        speaker.optimus(f"Target file not found: {options.file}")
        return True
    if not 1 <= options.workers <= 200 or not 0 <= options.retries <= 5:
        speaker.optimus("Workers must be 1-200 and retries must be 0-5.")
        return True
    if options.timeout <= 0 or options.browser_limit < 1:
        speaker.optimus("Timeout must be positive and browser limit must be at least 1.")
        return True
    if options.output.suffix.casefold() != ".json":
        speaker.optimus("--output must use the .json extension.")
        return True

    try:
        targets = monitor_batch._read_targets(options.file)
    except (OSError, UnicodeError):
        speaker.optimus("I couldn't read the target list as UTF-8.")
        return True
    if not targets:
        speaker.optimus("The target file contains no usable URLs.")
        return True
    if len(targets) > 100_000:
        speaker.optimus("A single mission is limited to 100,000 targets.")
        return True

    started = datetime.now(timezone.utc)
    batch_id = started.strftime("mission-%Y%m%dT%H%M%S%fZ")
    output_path = options.output.expanduser()
    excel_path = output_path.with_suffix(".xlsx")
    load_dotenv()

    mission_report("OPTIMUS PRIME | AUTONOMOUS MISSION")
    report({
        "Mission ID": batch_id,
        "Targets loaded": f"{len(targets):,}",
        "HTTP workers": str(options.workers),
        "Retries": str(options.retries),
        "Browser investigations": "Disabled by request" if options.no_browser else "Automatic when Playwright is installed",
        "Nemotron review": "Disabled by request" if options.no_ai else ("Available if NVIDIA_API_KEY is configured" if os.getenv("NVIDIA_API_KEY") else "Not configured; local analysis only"),
    })
    speaker.optimus("Autobots, roll out. I will coordinate the mission and deliver one consolidated report.")

    batch_args = [
        str(options.file), "--workers", str(options.workers),
        "--retries", str(options.retries), "--timeout", str(options.timeout),
        "--batch-id", batch_id, "--output", str(excel_path),
    ]
    jazz_enabled = not options.no_browser and importlib.util.find_spec("playwright") is not None
    if jazz_enabled:
        batch_args.extend([
            "--browser", "--browser-limit", str(options.browser_limit),
            "--browser-workers", "2",
        ])
        speaker.jazz("Playwright is available. I will inspect a bounded sample of failed websites.")
    elif not options.no_browser:
        speaker.jazz("Browser engine is not installed. HTTP monitoring continues; install the browser extra to enable me.")

    # Existing batch pipeline delegates to Ironhide, Bumblebee and Ratchet,
    # then to Jazz for a bounded set of failures when browser support exists.
    monitor_batch.execute(batch_args)

    try:
        with EvidenceStore() as store:
            recent = store.list_observations(limit=max(100, len(targets) + 20))
    except Exception as exc:
        speaker.optimus(f"Could not reload mission evidence ({type(exc).__name__}). The batch output above remains available.")
        return True

    observations = [
        item for item in recent
        if item.observed_at.astimezone(timezone.utc) >= started
    ]
    if not observations:
        speaker.optimus("No new observations were persisted. I cannot produce an evidence-based final analysis.")
        return True

    commander = OptimusPrime(AutobotRegistry([Prowl(), Perceptor(), Wheeljack()]))
    serialized = [item.to_dict() for item in observations]

    speaker.prowl("Correlating failures into candidate incidents. Correlation is not proof of root cause.")
    incidents = commander.execute(Mission(
        name="Mission incident correlation", assigned_to="Prowl",
        target=batch_id, result={"observations": serialized},
    )).result["incidents"]

    speaker.perceptor("Calculating service reliability, failure distribution and latency outliers.")
    metrics = commander.execute(Mission(
        name="Mission service metrics", assigned_to="Perceptor",
        target=batch_id, result={"observations": serialized},
    )).result
    metrics = _redact_metrics(metrics)

    speaker.wheeljack("Comparing observed response times by host. This is a live-run comparison, not a controlled benchmark.")
    latency_samples: dict[str, list[float]] = {}
    for item in observations:
        if item.duration_ms is not None:
            latency_samples.setdefault(_host(item.target), []).append(float(item.duration_ms))
    wheeljack_result = (
        commander.execute(Mission(
            name="Mission response-time comparison", assigned_to="Wheeljack",
            target=batch_id, result={"samples": latency_samples},
        )).result
        if latency_samples else {
            "winner_by_latency": None, "candidates": [],
            "limitations": ["No response-time samples were available."],
        }
    )

    failed = [item for item in observations if item.outcome == "failure"]
    successful = [item for item in observations if item.outcome == "success"]
    ai_review: dict[str, object] = {
        "status": "skipped",
        "reason": "Disabled by operator" if options.no_ai else "NVIDIA_API_KEY is not configured",
        "review": None,
    }
    if not options.no_ai and os.getenv("NVIDIA_API_KEY"):
        speaker.optimus("Requesting Nemotron Ultra's advisory review of the redacted mission summary.")
        safe_payload = {
            "mission_id": batch_id,
            "metrics": metrics,
            "candidate_incidents": _safe_incidents(incidents[:25]),
            "observations": _safe_evidence(observations[:200]),
            "note": "Hostnames and operational metrics only. URL paths, query strings, credentials and request bodies are excluded.",
        }
        try:
            ai_review = {
                "status": "completed", "reason": None,
                "review": NemotronClient().review(safe_payload),
            }
        except (NemotronError, ValueError) as exc:
            ai_review = {
                "status": "unavailable", "reason": str(exc), "review": None,
            }
            speaker.optimus(f"Nemotron review unavailable: {exc}. Deterministic analysis is complete.")

    report_payload = {
        "product": "Optimus Prime", "version": "1.300",
        "mission_id": batch_id, "started_at": started.isoformat(),
        "completed_at": datetime.now(timezone.utc).isoformat(),
        "target_count": len(targets), "observation_count": len(observations),
        "success_count": len(successful), "failure_count": len(failed),
        "failure_categories": dict(Counter(item.error_kind or "unknown" for item in failed)),
        "observations": _safe_evidence(observations),
        "perceptor": metrics,
        "prowl": {"incident_count": len(incidents), "incidents": incidents},
        "wheeljack": wheeljack_result,
        "jazz": {
            "enabled": jazz_enabled,
            "investigated_limit": options.browser_limit if jazz_enabled else 0,
            "evidence_file": f"reports/jazz-batch-{batch_id}.json" if jazz_enabled else None,
        },
        "nemotron": ai_review,
        "artifacts": {"excel": str(excel_path), "json": str(output_path)},
        "limitations": [
            "HTTP monitoring confirms only the tested URL response at observation time.",
            "Prowl reports time correlation, not confirmed shared root cause.",
            "Wheeljack compares this run's response samples; it is not a controlled performance benchmark.",
            "Nemotron output, when available, is advisory and must be checked against evidence.",
            "DNS rebinding is not fully prevented; this remains a local CLI, not a public multi-user scanning service.",
        ],
    }

    try:
        output_path.parent.mkdir(parents=True, exist_ok=True)
        output_path.write_text(
            json.dumps(report_payload, indent=2, ensure_ascii=False),
            encoding="utf-8",
        )
    except OSError as exc:
        speaker.optimus(f"Final JSON report could not be saved ({type(exc).__name__}).")

    mission_report("OPTIMUS PRIME | FINAL MISSION REPORT")
    success_rate = metrics.get("success_rate_percent")
    report({
        "Mission": batch_id, "Targets requested": f"{len(targets):,}",
        "Observations recorded": f"{len(observations):,}",
        "Responding": f"{len(successful):,}", "Failed": f"{len(failed):,}",
        "Success rate": f"{success_rate}%" if success_rate is not None else "N/A",
        "Candidate incidents": str(len(incidents)),
        "Latency outliers": str(len(metrics.get("latency_anomalies", []))),
        "Nemotron": str(ai_review["status"]).upper(),
        "Excel report": str(excel_path), "Final JSON": str(output_path),
    })
    if failed:
        print(f"{Theme.WARNING}{Icons.WARNING} Top failure categories:{Theme.RESET}")
        for category, count in Counter(item.error_kind or "unknown" for item in failed).most_common(8):
            print(f"  {Theme.ERROR}{category:<24}{Theme.RESET} {count}")
    if incidents:
        print(f"{Theme.WARNING}{Icons.WARNING} Prowl identified {len(incidents)} candidate incident cluster(s). See the JSON report for timelines.{Theme.RESET}")
    if ai_review.get("review"):
        print()
        print(f"{Theme.BRIGHT}{Theme.PERCEPTOR}NEMOTRON ULTRA | ADVISORY REVIEW{Theme.RESET}")
        print(str(ai_review["review"]))
    speaker.optimus("Mission complete. All available local analyses have been consolidated into the final report.")
    return True
