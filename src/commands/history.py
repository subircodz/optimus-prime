"""Display persisted monitoring observations."""

import sqlite3

from src.core import speaker
from src.shared.target_validation import sanitize_url
from src.storage import EvidenceStore
from src.ui.layouts import mission_report, report


def execute(arguments: list[str]) -> bool:
    """Show the latest observations, optionally filtered by exact target URL."""

    target = sanitize_url(arguments[0]) if arguments else None

    try:
        with EvidenceStore() as evidence_store:
            observations = evidence_store.list_observations(
                target=target,
                limit=20,
            )
            diagnostic_map = {
                observation.id: evidence_store.list_diagnostics(observation.id)
                for observation in observations
            }
    except (sqlite3.Error, OSError):
        speaker.optimus("I couldn't access the local evidence database.")
        return True

    if not observations:
        speaker.optimus("No saved monitoring observations were found.")
        return True

    mission_report("Recent Monitoring History")
    for observation in observations:
        diagnostics = diagnostic_map.get(observation.id, [])
        report({
            "Observation ID": observation.id,
            "Observed At": observation.observed_at.isoformat(),
            "Target": observation.target,
            "Outcome": observation.outcome,
            "HTTP Status": (
                str(observation.status_code)
                if observation.status_code is not None
                else "No response"
            ),
            "Duration": (
                f"{observation.duration_ms:.2f} ms"
                if observation.duration_ms is not None
                else "Not measured"
            ),
            "Error": observation.error_kind or "None",
            "Attempts": str(observation.attempts),
            "Earlier Failures": (
                ", ".join(observation.retry_errors) or "None"
            ),
            "Ratchet Diagnosis": (
                diagnostics[0].summary if diagnostics else "No diagnosis saved"
            ),
        })
        print()

    return True
