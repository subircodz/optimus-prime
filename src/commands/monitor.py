"""Run a real HTTP availability check through Bumblebee."""

from src.autobots.bumblebee.monitor import Bumblebee
from src.core import speaker
from src.ui.layouts import mission_report, report


def execute(arguments: list[str]) -> bool:
    """Run one HTTP check and display the observed result."""

    if not arguments:
        speaker.optimus("Commander, please specify a website URL to monitor.")
        return True

    target = arguments[0]
    speaker.optimus("Assigning the HTTP monitoring task to Bumblebee.")
    speaker.bumblebee("On it, Commander. I'll check the target and report facts.")

    with Bumblebee() as bumblebee:
        observation = bumblebee.monitor(target)

    mission_report("Bumblebee HTTP Availability Report")
    report({
        "Target": observation.target,
        "Result": "Responding" if observation.outcome == "success" else "Failed",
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
    })

    speaker.optimus(
        "Bumblebee's check is complete. The report contains the observed result."
    )
    return True
