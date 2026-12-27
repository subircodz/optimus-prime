"""Optimus Prime application bootstrap."""

import shlex
import sys

from src.core.command_center import run
from src.core.mission_dispatcher import MissionDispatcher
from src.ui.banner import print_banner


def main() -> None:
    """Start the interactive console or execute one direct command."""
    print_banner()
    if len(sys.argv) > 1:
        MissionDispatcher().dispatch(shlex.join(sys.argv[1:]))
        return
    run()
