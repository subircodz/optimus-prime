"""
Optimus Prime
Monitor Command

Temporary implementation.

This command simulates a monitoring mission so that the
Command Center interaction can be demonstrated before the
actual Monitoring Engine is developed.
"""

from time import sleep

from src.core import speaker
from src.dialogues import bumblebee, optimus
from src.ui.layouts import mission_report, report
from src.ui.spinner import Spinner
from src.ui.theme import Theme


def execute(arguments: list[str]) -> bool:
    """
    Simulate a monitoring mission.

    Parameters
    ----------
    arguments : list[str]

    Returns
    -------
    bool
    """

    if not arguments:
        speaker.optimus(
            "Commander, please specify a website to monitor."
        )
        return True

    url = arguments[0]

    # Optimus assigns the mission

    speaker.optimus(
        optimus.speak("mission_assign")
    )

    sleep(1)

    # Bumblebee accepts

    speaker.bumblebee(
        bumblebee.speak("mission_start")
    )

    sleep(1)

    spinner = Spinner(color=Theme.BUMBLEBEE)

    spinner.start("Connecting to target...")
    sleep(2)
    spinner.success("Connection established")

    spinner.start("Collecting response...")
    sleep(2)
    spinner.success("Response received")

    spinner.start("Analyzing infrastructure...")
    sleep(2)
    spinner.success("Analysis complete")

    mission_report("Website Availability Report")

    report({

        "Target": url,

        "Status": "Online",

        "HTTP Status": "200 OK",

        "Response Time": "214 ms",

        "Server": "nginx",

    })

    sleep(1)

    speaker.optimus(
        optimus.speak("mission_complete")
    )

    return True