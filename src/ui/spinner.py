"""
Optimus Prime
Enterprise Digital Infrastructure Intelligence Platform

Mission Spinner

Provides a single-line animated spinner for long-running tasks.

Example

⠋ Connecting to target...
✔ Connected

The spinner is responsible only for rendering progress.
It contains no business logic.
"""

from itertools import cycle
import sys
import threading
import time

from src.ui.theme import Theme


_FRAMES = (
    "⠋",
    "⠙",
    "⠹",
    "⠸",
    "⠼",
    "⠴",
    "⠦",
    "⠧",
    "⠇",
    "⠏",
)


class Spinner:
    """
    Displays a single-line animated spinner.

    One spinner should represent one task.
    """

    def __init__(self, color: str = Theme.INFO):

        self._frames = cycle(_FRAMES)
        self._running = False
        self._thread = None
        self._message = ""
        self._color = color

    # ======================================================
    # Public API
    # ======================================================

    def start(self, message: str) -> None:
        """
        Start the spinner.
        """

        self._message = message
        self._running = True

        self._thread = threading.Thread(
            target=self._animate,
            daemon=True
        )

        self._thread.start()

    def stop(self) -> None:
        """
        Stop the spinner animation.
        """

        self._running = False

        if self._thread:
            self._thread.join()

    def success(self, message: str) -> None:
        """
        Finish with a success message.
        """

        self._finish(
            symbol="✔",
            color=Theme.SUCCESS,
            message=message
        )

    def warning(self, message: str) -> None:
        """
        Finish with a warning message.
        """

        self._finish(
            symbol="⚠",
            color=Theme.WARNING,
            message=message
        )

    def error(self, message: str) -> None:
        """
        Finish with an error message.
        """

        self._finish(
            symbol="✖",
            color=Theme.ERROR,
            message=message
        )

    # ======================================================
    # Internal Methods
    # ======================================================

    def _animate(self) -> None:
        """
        Animate the spinner until stopped.
        """

        while self._running:

            frame = next(self._frames)

            sys.stdout.write(
                f"\r{self._color}{frame} {self._message}{Theme.RESET}"
            )

            sys.stdout.flush()

            time.sleep(0.08)

    def _finish(
        self,
        symbol: str,
        color: str,
        message: str
    ) -> None:
        """
        Stop the spinner, clear the current line,
        and display the final status message.
        """

        self.stop()

        # Move to beginning of line
        sys.stdout.write("\r")

        # Clear the previous spinner text
        sys.stdout.write(" " * 120)

        # Move back again
        sys.stdout.write("\r")

        # Print final status
        sys.stdout.write(
            f"{color}{symbol} {message}{Theme.RESET}\n"
        )

        sys.stdout.flush()