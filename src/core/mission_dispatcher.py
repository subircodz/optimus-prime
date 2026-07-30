"""
Optimus Prime
Mission Dispatcher

Responsible for routing Commander instructions
to the correct mission.

The dispatcher never performs business logic.
Its responsibility is only to decide where
the mission should go.
"""

from src.commands.clear import execute as clear
from src.commands.exit import execute as exit_program
from src.commands.help import execute as help_command
from src.commands.status import execute as status
from src.commands.version import execute as version
from src.commands.monitor import execute as monitor


class MissionDispatcher:
    """
    Routes user commands to the appropriate mission.
    """

    def __init__(self):

        self._missions = {

            "help": help_command,

            "version": version,

            "status": status,

            "clear": clear,

            "exit": exit_program,

            "quit": exit_program,

            "monitor": monitor,
        }

    def dispatch(self, command: str) -> bool:
        """
        Execute a mission.

        Returns
        -------
        bool

        True
            Continue running.

        False
            Shut down Command Center.
        """

        command = command.strip().lower()

        if not command:
            return True

        parts = command.split()

        mission = parts[0]

        arguments = parts[1:]

        handler = self._missions.get(mission)

        if handler is None:

            print()

            print(
                "Unknown command. Type 'help' to view available commands."
            )

            print()

            return True

        return handler(arguments)