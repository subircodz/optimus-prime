"""Run a secured monitoring mission coordinated by Optimus Prime."""

import sqlite3

from src.autobots.bumblebee import Bumblebee
from src.autobots.ironhide import Ironhide
from src.autobots.optimus import OptimusPrime
from src.autobots.ratchet import Ratchet
from src.core import speaker
from src.core.mission import Mission
from src.core.registry import AutobotRegistry
from src.models.diagnostic import Diagnostic
from src.models.observation import Observation
from src.models.security_assessment import SecurityAssessment
from src.storage import EvidenceStore
from src.ui.layouts import mission_report, report


def execute(arguments: list[str]) -> bool:
    """Gate the target with Ironhide, then assign monitoring and diagnosis."""

    if not arguments:
        speaker.optimus("Commander, please specify a website URL to monitor.")
        return True

    target = arguments[0]
    speaker.optimus("I'll coordinate the mission and assign the right specialists.")

    with Bumblebee() as bumblebee:
        ironhide = Ironhide()
        ratchet = Ratchet()
        registry = AutobotRegistry([ironhide, bumblebee, ratchet])
        optimus = OptimusPrime(registry)

        speaker.ironhide("I'll check the target against our outbound safety policy.")
        security_mission = Mission(
            name="Target safety assessment",
            assigned_to="Ironhide",
            target=target,
        )
        security_result = optimus.execute(security_mission)
        security = SecurityAssessment.from_dict(
            security_result.result["security_assessment"]
        )

        if not security.allowed:
            mission_report("Ironhide Security Assessment")
            report({
                "Target": security.target,
                "Security Gate": "Blocked",
                "Rule": security.rule_id,
                "Assessment": security.summary,
                "Validation Attempts": str(security.attempts),
                "Earlier DNS Failures": (
                    ", ".join(security.retry_errors) or "None"
                ),
            })
            speaker.ironhide("Target blocked. No HTTP request was made.")
            return True

        speaker.bumblebee("Target approved by Ironhide. I'll perform the HTTP check.")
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
        "Ironhide Gate": "Allowed",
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
