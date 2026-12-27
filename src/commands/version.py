"""Display the installed Optimus Prime version."""

from src.version import VERSION
from src.ui.theme import Theme


def execute(arguments: list[str]) -> bool:
    print()
    print(f"{Theme.BRIGHT}{Theme.TITLE}Optimus Prime{Theme.RESET}")
    print(f"Version : v{VERSION}")
    print()
    return True
