"""
Optimus Prime
Enterprise Digital Infrastructure Intelligence Platform

Console Rendering Engine

The Console module is responsible for rendering everything
displayed in the terminal.

Business logic must never call print() directly.
Always use the helper functions provided here.
"""

from src.ui.theme import Theme


# ==========================================================
# Basic Layout
# ==========================================================

def blank(lines: int = 1) -> None:
    """
    Print one or more blank lines.
    """
    print("\n" * lines, end="")


def separator(
    length: int = 60,
    color: str = Theme.BORDER
) -> None:
    """
    Print a horizontal separator.
    """

    print(
        color +
        "─" * length +
        Theme.RESET
    )


# ==========================================================
# Titles
# ==========================================================

def title(text: str) -> None:
    """
    Display a section title.
    """

    blank()

    print(
        Theme.BRIGHT +
        Theme.TITLE +
        text +
        Theme.RESET
    )

    separator()

    blank()


def subtitle(text: str) -> None:
    """
    Display a subtitle.
    """

    print(
        Theme.SUBTITLE +
        text +
        Theme.RESET
    )


# ==========================================================
# Messages
# ==========================================================

def info(message: str) -> None:
    """
    Display an informational message.
    """

    print(
        Theme.INFO +
        message +
        Theme.RESET
    )


def success(message: str) -> None:
    """
    Display a success message.
    """

    print(
        Theme.SUCCESS +
        "✔ " +
        message +
        Theme.RESET
    )


def warning(message: str) -> None:
    """
    Display a warning message.
    """

    print(
        Theme.WARNING +
        "⚠ " +
        message +
        Theme.RESET
    )


def error(message: str) -> None:
    """
    Display an error message.
    """

    print(
        Theme.ERROR +
        "✖ " +
        message +
        Theme.RESET
    )


# ==========================================================
# Character Dialogue
# ==========================================================

def character(
    name: str,
    icon: str,
    color: str,
    message: str
) -> None:
    """
    Display dialogue from an Autobot.

    Example

    🚛 Optimus Prime
    ────────────────────────────────────────────────
    Mission assigned.
    """

    blank()

    print(
        Theme.BRIGHT +
        color +
        f"{icon} {name}" +
        Theme.RESET
    )

    separator(color=color)

    print(
        color +
        message +
        Theme.RESET
    )

    blank()


# ==========================================================
# Data Display
# ==========================================================

def key_value(
    key: str,
    value: str
) -> None:
    """
    Display a key-value pair.
    """

    print(
        f"{key:<18}: {value}"
    )


def table(data: dict[str, str]) -> None:
    """
    Display a dictionary as a table.
    """

    for key, value in data.items():
        key_value(key, value)


# ==========================================================
# Mission Helpers
# ==========================================================

def mission(title_text: str) -> None:
    """
    Display a mission heading.
    """

    blank()

    print(
        Theme.BRIGHT +
        Theme.TITLE +
        f"🎯 {title_text}" +
        Theme.RESET
    )

    separator()

    blank()


def mission_complete() -> None:
    """
    Display mission completion.
    """

    blank()

    success("Mission completed successfully.")

    separator()

    blank()