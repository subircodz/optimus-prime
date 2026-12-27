"""Run a monitoring mission coordinated by Optimus Prime."""

import sqlite3

from src.autobots.bumblebee import Bumblebee
from src.autobots.optimus import OptimusPrime
from src.autobots.ratchet import Ratchet
from src.core import speaker
from src.core.mission import Mission
from src.core.registry import AutobotRegistry
from src.models.diagnostic import Diagnostic
from src.models.observation import Observation
from src.storage import EvidenceStore
from src.ui.layouts import mission_report, report


def execute(arguments: list[str]) -> bool:
    """Assign HTTP monitoring to Bumblebee and diagnosis to Ratchet."""

    if not arguments:
        speaker.optimus("Commander, please specify a website URL to monitor.")
        return True

    target = arguments[0]
    speaker.optimus("I'll coordinate this mission and assign the right specialists.")
    speaker.bumblebee("On it, Commander. I'll check the target and report facts.")

    with Bumblebee() as bumblebee:
        ratchet = Ratchet()
        registry = AutobotRegistry([bumblebee, ratchet])
        optimus = OptimusPrime(registry)

        monitoring_mission = Mission(
            name="Website availability",
            assigned_to="Bumblebee",
            target=target,
        )
        completed_mission = optimus.execute(monitoring_mission)

        observation = Observation.from_dict(completed_mission.result)

        speaker.ratchet("I'll classify the result using the recorded evidence.")
        diagnostic_mission = Mission(
            name="Technical diagnosis",
            assigned_to="Ratchet",
            target=target,
            result={"observation": observation.to_dict()},
        )
        diagnosed_mission = optimus.execute(diagnostic_mission)

    diagnostic = Diagnostic.from_dict(
        diagnosed_mission.result["diagnostic"]
    )

    try:
        with EvidenceStore() as evidence_store:
            saved = evidence_store.save_observation(observation)
            diagnostic_saved = evidence_store.save_diagnostic(diagnostic)
            recent_count = len(
                evidence_store.list_observations(
                    target=observation.target,
                    limit=10,
                )
            )
    except (sqlite3.Error, OSError):
        saved = False
        diagnostic_saved = False
        recent_count = 0
        speaker.optimus(
            "The HTTP check finished, but I couldn't save its evidence locally."
        )

    mission_report("Optimus Prime Monitoring Report")
    report({
        "Target": observation.target,
        "Monitoring": completed_mission.status,
        "HTTP Result": (
            "Responding" if observation.outcome == "success" else "Failed"
        ),
        "HTTP Status": (
            str(observation.status_code)
            if observation.status_code is not None
            else "No HTTP response"
        ),
        "Response Time": (
            f"{observation.duration_ms:.2f} ms"
            if observation.duration_ms is not None
            else "Not measured"
        ),
        "Final URL": observation.final_url or "Unavailable",
        "Redirect": observation.redirect_location or "None",
        "Ratchet Diagnosis": diagnostic.summary,
        "Severity": diagnostic.severity.upper(),
        "Evidence Saved": "Yes" if saved else "No",
        "Diagnosis Saved": "Yes" if diagnostic_saved else "No",
        "Recent Checks": str(recent_count),
    })

    speaker.optimus(
        "The specialists have completed their assignments. Results are ready."
    )
    return True
