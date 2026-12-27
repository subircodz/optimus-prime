"""
Optimus Prime Mission Dispatcher.

Routes Commander instructions to command handlers. The dispatcher does not
perform business logic.
"""

from src.commands.ai_review import execute as ai_review
from src.commands.clear import execute as clear
from src.commands.exit import execute as exit_program
from src.commands.help import execute as help_command
from src.commands.history import execute as history
from src.commands.incidents import execute as incidents
from src.commands.investigate import execute as investigate
from src.commands.monitor import execute as monitor
from src.commands.monitor_batch import execute as monitor_batch
from src.commands.perceptor import execute as perceptor
from src.commands.status import execute as status
from src.commands.team import execute as team
from src.commands.version import execute as version
from src.commands.wheeljack import execute as wheeljack


class MissionDispatcher:
    """Route user commands to their command handlers."""

    def __init__(self) -> None:
        self._missions = {
            "help": help_command,
            "version": version,
            "status": status,
            "team": team,
            "investigate": investigate,
            "clear": clear,
            "exit": exit_program,
            "quit": exit_program,
            "monitor": monitor,
            "monitor-batch": monitor_batch,
            "history": history,
            "incidents": incidents,
            "perceptor": perceptor,
            "wheeljack": wheeljack,
            "ai-review": ai_review,
        }

    def dispatch(self, command: str) -> bool:
        """Execute the command and return whether the command center continues."""
        command = command.strip()
        if not command:
            return True
        parts = command.split(maxsplit=1)
        handler = self._missions.get(parts[0].casefold())
        if handler is None:
            print()
            print("Unknown command. Type 'help' to view available commands.")
            print()
            return True
        arguments = parts[1].split() if len(parts) == 2 else []
        return handler(arguments)
