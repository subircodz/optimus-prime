"""
Optimus Prime Mission Dispatcher.
"""

import shlex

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
from src.commands.run_mission import execute as run_mission
from src.commands.status import execute as status
from src.commands.team import execute as team
from src.commands.version import execute as version
from src.commands.wheeljack import execute as wheeljack


class MissionDispatcher:
    """Route Commander instructions to their handlers."""

    def __init__(self) -> None:
        self._missions = {
            "run": run_mission, "mission": run_mission,
            "help": help_command, "version": version, "status": status,
            "team": team, "investigate": investigate, "clear": clear,
            "exit": exit_program, "quit": exit_program,
            "monitor": monitor, "monitor-batch": monitor_batch,
            "history": history, "incidents": incidents,
            "perceptor": perceptor, "wheeljack": wheeljack, "ai-review": ai_review,
        }

    def dispatch(self, command: str) -> bool:
        """Execute a command while preserving quoted file paths and URLs."""
        try:
            parts = shlex.split(command.strip())
        except ValueError:
            print("Invalid command quoting. Check the quotes and try again.")
            return True
        if not parts:
            return True
        handler = self._missions.get(parts[0].casefold())
        if handler is None:
            print()
            print("Unknown command. Type 'help' to view every command.")
            print()
            return True
        return handler(parts[1:])
