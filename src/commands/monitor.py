"""Run and persist a real HTTP availability mission."""

import sqlite3

from src.autobots.bumblebee import Bumblebee
from src.autobots.optimus import OptimusPrime
from src.core import speaker
from src.core.mission import Mission
from src.core.registry import AutobotRegistry
from src.models.observation import Observation
from src.storage import EvidenceStore
from src.ui.layouts import mission_report, report


def execute(arguments: list[str]) -> bool:
    """Assign one website availability mission to Bumblebee."""

    if not arguments:
        speaker.optimus("Commander, please specify a website URL to monitor.")
        return True

    target = arguments[0]
    speaker.optimus("I'll coordinate this mission and assign the right specialist.")
    speaker.bumblebee("On it, Commander. I'll check the target and report facts.")

    with Bumblebee() as bumblebee:
        registry = AutobotRegistry([bumblebee])
        optimus = OptimusPrime(registry)
        mission = Mission(
            name="Website availability",
            assigned_to="Bumblebee",
            target=target,
        )
        completed_mission = optimus.execute(mission)

    result = completed_mission.result
    observation = Observation.from_dict(result)

    try:
        with EvidenceStore() as evidence_store:
            saved = evidence_store.save_observation(observation)
            recent_count = len(
                evidence_store.list_observations(
                    target=observation.target,
                    limit=10,
                )
            )
    except (sqlite3.Error, OSError):
        saved = False
        recent_count = 0
        speaker.optimus(
            "The HTTP check finished, but I couldn't save its evidence locally."
        )

    mission_report("Bumblebee HTTP Availability Report")
    report({
        "Target": observation.target,
        "Mission": completed_mission.status,
        "Result": (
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
        "Error": observation.error_kind or "None",
        "Evidence Saved": "Yes" if saved else "No",
        "Recent Checks": str(recent_count),
    })

    speaker.optimus(
        "Bumblebee has completed his assignment. Mission results are ready."
    )
    return True
