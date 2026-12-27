"""
Optimus Prime
Speaker

Provides a unified interface for all character dialogue.

The rest of the application should never call
console.character() directly.
"""

from src.ui import console
from src.ui.icons import Icons
from src.ui.theme import Theme


def optimus(message: str) -> None:
    """
    Display dialogue from Optimus Prime.
    """

    console.character(
        name="Optimus Prime",
        icon=Icons.OPTIMUS,
        color=Theme.OPTIMUS,
        message=message
    )


def bumblebee(message: str) -> None:
    """
    Display dialogue from Bumblebee.
    """

    console.character(
        name="Bumblebee",
        icon=Icons.BUMBLEBEE,
        color=Theme.BUMBLEBEE,
        message=message
    )


def ratchet(message: str) -> None:
    """
    Display dialogue from Ratchet.
    """

    console.character(
        name="Ratchet",
        icon=Icons.RATCHET,
        color=Theme.RATCHET,
        message=message
    )


def ironhide(message: str) -> None:
    """
    Display dialogue from Ironhide.
    """

    console.character(
        name="Ironhide",
        icon=Icons.IRONHIDE,
        color=Theme.IRONHIDE,
        message=message
    )


def jazz(message: str) -> None:
    """
    Display dialogue from Jazz.
    """

    console.character(
        name="Jazz",
        icon=Icons.JAZZ,
        color=Theme.JAZZ,
        message=message
    )


def wheeljack(message: str) -> None:
    """
    Display dialogue from Wheeljack.
    """

    console.character(
        name="Wheeljack",
        icon=Icons.WHEELJACK,
        color=Theme.WHEELJACK,
        message=message
    )


def perceptor(message: str) -> None:
    """
    Display dialogue from Perceptor.
    """

    console.character(
        name="Perceptor",
        icon=Icons.PERCEPTOR,
        color=Theme.PERCEPTOR,
        message=message
    )

def prowl(message: str) -> None:
    """Display dialogue from Prowl."""

    console.character(
        name="Prowl",
        icon=Icons.PROWL,
        color=Theme.PROWL,
        message=message,
    )
