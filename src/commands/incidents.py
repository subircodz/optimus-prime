"""Analyze saved observations and display Prowl's candidate incidents."""

import sqlite3

from src.autobots.optimus import OptimusPrime
from src.autobots.prowl import Prowl
from src.core import speaker
from src.core.mission import Mission
from src.core.registry import AutobotRegistry
from src.storage import EvidenceStore
from src.ui.layouts import mission_report, report


def execute(arguments: list[str]) -> bool:
    """Ask Prowl to correlate recent stored failures."""

    if arguments:
        speaker.optimus("The incidents command currently accepts no arguments.")
        return True

    try:
        with EvidenceStore() as evidence_store:
            observations = evidence_store.list_observations(limit=100)
    except (sqlite3.Error, OSError):
        speaker.optimus("I couldn't access the local evidence database.")
        return True

    if not observations:
        speaker.optimus("There are no saved observations to investigate yet.")
        return True

    speaker.prowl("I'll correlate the recorded failures. No cause will be assumed.")
    prowl = Prowl()
    optimus = OptimusPrime(AutobotRegistry([prowl]))
    mission = Mission(
        name="Incident correlation",
        assigned_to="Prowl",
        target="recent monitoring history",
        result={
            "observations": [item.to_dict() for item in observations],
        },
    )
    completed = optimus.execute(mission)
    incidents = completed.result["incidents"]

    if not incidents:
        speaker.prowl("No failed checks were found in the recent evidence.")
        return True

    mission_report("Prowl Candidate Incident Report")
    report({
        "Candidate Incidents": str(len(incidents)),
        "Observations Reviewed": str(len(observations)),
        "Correlation Window": f"{Prowl.DEFAULT_WINDOW_SECONDS} seconds",
    })

    for incident in incidents:
        print()
        report({
            "Incident ID": str(incident["id"]),
            "State": str(incident["state"]),
            "First Seen": str(incident["first_seen"]),
            "Last Seen": str(incident["last_seen"]),
            "Affected Targets": ", ".join(incident["affected_targets"]),
            "Observation Count": str(len(incident["observation_ids"])),
            "Correlation Rule": str(incident["correlation_rule"]),
            "Hypothesis": str(incident["hypothesis"]),
            "Hypothesis Status": str(incident["hypothesis_status"]),
        })

        for event in incident["timeline"]:
            report({
                "  Event": str(event["observed_at"]),
                "  Target": str(event["target"]),
                "  HTTP": str(event["status_code"] or "No response"),
                "  Error": str(event["error_kind"] or "None"),
            })

    speaker.prowl(
        "These are time-based correlations, not confirmed root causes."
    )
    return True
