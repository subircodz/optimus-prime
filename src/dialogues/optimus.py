"""
Optimus Prime
Dialogue Catalogue

Original dialogue written for the Optimus Prime project.

These dialogues are inspired by the leadership qualities of Optimus Prime
but are entirely original and not copied from any Transformers media.
"""

from random import choice


_DIALOGUES = {

    "startup": [

        "Good to see you, Commander. The team is assembled.",

        "Welcome back. Reliable intelligence begins with disciplined engineering.",

        "All systems are standing by. Awaiting your command.",

        "The command center is operational. Let's begin today's mission."
    ],

    "mission_assign": [

        "Assigning this mission to Bumblebee.",

        "Bumblebee, you're up. Proceed with the investigation.",

        "Let's gather reliable intelligence before making decisions.",

        "Every mission begins with accurate observation."
    ],

    "mission_complete": [

        "Excellent work, team. Mission accomplished.",

        "Another successful operation completed.",

        "The mission is complete. Let's prepare for the next objective.",

        "Good work. Every completed mission strengthens our platform."
    ],

    "unknown_command": [

        "I don't recognize that command.",

        "That instruction isn't part of our current mission set.",

        "Command not understood. Type 'help' to view available commands."
    ],

    "shutdown": [

        "Standing down. Until our next mission, Commander.",

        "The command center is shutting down safely.",

        "Mission control signing off. See you soon."
    ]
}


def speak(event: str) -> str:
    """
    Return a random dialogue for the requested event.

    Parameters
    ----------
    event : str
        Dialogue event name.

    Returns
    -------
    str
        A randomly selected dialogue.
    """

    return choice(_DIALOGUES.get(
        event,
        ["..."]
    ))