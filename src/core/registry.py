"""Registry for specialist Autobots available to the mission coordinator."""

from collections.abc import Iterable

from src.autobots.base import Autobot


class AutobotRegistry:
    """Store specialists by their unique, case-insensitive name."""

    def __init__(self, autobots: Iterable[Autobot] = ()) -> None:
        self._autobots: dict[str, Autobot] = {}
        for autobot in autobots:
            self.register(autobot)

    def register(self, autobot: Autobot) -> None:
        """Register one specialist, rejecting duplicate names."""

        key = autobot.name.casefold()
        if key in self._autobots:
            raise ValueError(f"An Autobot named {autobot.name!r} is already registered")
        self._autobots[key] = autobot

    def get(self, name: str) -> Autobot:
        """Return a registered specialist by name."""

        try:
            return self._autobots[name.casefold()]
        except KeyError as exc:
            raise KeyError(f"No specialist named {name!r} is registered") from exc
