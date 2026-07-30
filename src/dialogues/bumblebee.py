"""
Optimus Prime
Enterprise Digital Infrastructure Intelligence Platform

Bumblebee Dialogue Catalogue

Original dialogue written specifically for Optimus Prime.

Bumblebee is enthusiastic, optimistic and always ready
to investigate digital infrastructure.
"""

from random import choice


DIALOGUES = {

    "mission_start": [

        "On it, Commander.",

        "Rolling out. I'll report back soon.",

        "Heading to the target now.",

        "Let's see what this system has to tell us.",

        "I'll check it out.",

    ],

    "connecting": [

        "Establishing a connection.",

        "Making first contact.",

        "Reaching out to the target.",

        "Trying to establish communication.",

    ],

    "connected": [

        "Connection established.",

        "We're in. Everything looks stable.",

        "Target is responding.",

        "Communication channel is open.",

    ],

    "collecting": [

        "Gathering information.",

        "Collecting infrastructure details.",

        "Reading the response.",

        "Inspecting what the server is telling us.",

    ],

    "analysis": [

        "Looking through the collected data.",

        "Checking for anything unusual.",

        "Everything is coming together.",

        "Almost finished with the analysis.",

    ],

    "mission_complete": [

        "Mission complete. Everything has been reported.",

        "I've finished my inspection.",

        "Reporting back, Commander.",

        "The target has been fully inspected.",

    ],

    "target_unreachable": [

        "I couldn't reach the target.",

        "Something blocked the connection.",

        "No response from the destination.",

        "We'll need another attempt.",

    ]

}


def speak(category: str) -> str:
    """
    Return a random dialogue for the requested category.
    """

    return choice(
        DIALOGUES.get(
            category,
            ["..."]
        )
    )