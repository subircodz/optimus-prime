"""
Optimus Prime
Enterprise Digital Infrastructure Intelligence Platform

Command Center

The Command Center is responsible only for interacting with
the Commander. It receives commands and forwards them to the
Mission Dispatcher.
"""

from src.core.mission_dispatcher import MissionDispatcher

PROMPT = "Optimus> "


def run() -> None:
    """
    Start the interactive command loop.
    """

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