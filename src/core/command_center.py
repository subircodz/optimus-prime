"""
Optimus Prime Command Center.
"""

from src.core.mission_dispatcher import MissionDispatcher
from src.ui.theme import Theme

PROMPT = f"{Theme.BRIGHT}{Theme.OPTIMUS}Optimus> {Theme.RESET}"


def run() -> None:
    """Start the interactive command loop."""
    dispatcher = MissionDispatcher()
    while True:
        try:
            command = input(PROMPT)
            if not dispatcher.dispatch(command):
                break
        except KeyboardInterrupt:
            print()
            print("Use 'exit' to shut down Optimus Prime.")
            print()
        except EOFError:
            print()
            dispatcher.dispatch("exit")
            break
