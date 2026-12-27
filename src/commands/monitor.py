"""Run a real HTTP availability mission coordinated by Optimus Prime."""

from src.autobots.bumblebee import Bumblebee
from src.autobots.optimus import OptimusPrime
from src.core import speaker
from src.core.mission import Mission
from src.core.registry import AutobotRegistry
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
    mission_report("Bumblebee HTTP Availability Report")
    report({
        "Target": str(result.get("target", target)),
        "Mission": completed_mission.status,
        "Result": (
            "Responding" if result.get("outcome") == "success" else "Failed"
        ),
        "HTTP Status": (
            str(result["status_code"])
            if result.get("status_code") is not None
            else "No HTTP response"
        ),
        "Response Time": (
            f"{result['duration_ms']:.2f} ms"
            if result.get("duration_ms") is not None
            else "Not measured"
        ),
        "Final URL": str(result.get("final_url") or "Unavailable"),
        "Redirect": str(result.get("redirect_location") or "None"),
        "Error": str(result.get("error_kind") or "None"),
    })

    speaker.optimus(
        "Bumblebee has completed his assignment. Mission results are ready."
    )
    return True
