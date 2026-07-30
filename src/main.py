"""
Optimus Prime

Application bootstrap.
"""

from src.ui.banner import print_banner
from src.core.command_center import run


def main() -> None:
    """
    Start the Optimus Prime Command Center.
    """

    print_banner()
    run()