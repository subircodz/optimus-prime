"""
Optimus Prime
Enterprise Digital Infrastructure Intelligence Platform

Console Layouts

Reusable terminal layouts for the Command Center.

Layouts combine multiple rendering functions from console.py
to create reusable screens.

Layouts never contain business logic.
"""

from src.ui import console
from src.ui.icons import Icons
from src.ui.theme import Theme


# ==========================================================
# Sections
# ==========================================================

def section(title: str) -> None:
    """
    Display a section heading.
    """

    console.title(title)


def character(
    name: str,
    icon: str,
    color: str
) -> None:
    """
    Display a character heading.

    Example

    🐝 Bumblebee
    """

    console.title(
        f"{color}{icon} {name}{Theme.RESET}"
    )


def mission_report(title: str) -> None:
    """
    Display a mission report heading.
    """

    console.title(
        f"{Icons.REPORT} {title}"
    )


# ==========================================================
# Reports
# ==========================================================

def status(
    key: str,
    value: str
) -> None:

    console.key_value(key, value)


def report(
    items: dict[str, str]
) -> None:

    for key, value in items.items():
        console.key_value(key, value)


# ==========================================================
# Mission Footer
# ==========================================================

def mission_complete() -> None:

    console.blank()

    console.success("Mission complete.")

    console.blank()