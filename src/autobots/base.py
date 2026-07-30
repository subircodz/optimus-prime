"""
Optimus Prime
Base Autobot

Defines the common interface implemented by every Autobot.

Every Autobot receives a Mission, performs its assigned work,
updates the Mission, and returns it to the Command Center.
"""

from abc import ABC, abstractmethod

from src.core.mission import Mission


class Autobot(ABC):
    """
    Abstract base class for all Autobots.
    """

    name: str

    @abstractmethod
    def execute(self, mission: Mission) -> Mission:
        """
        Execute the assigned mission.

        Parameters
        ----------
        mission : Mission
            Mission assigned by Optimus Prime.

        Returns
        -------
        Mission
            Updated mission.
        """
        raise NotImplementedError