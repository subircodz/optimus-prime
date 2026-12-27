"""Optimus Prime: mission coordination and result consolidation."""

from datetime import datetime, timezone

from src.autobots.base import Autobot
from src.core.mission import Mission
from src.core.registry import AutobotRegistry


class OptimusPrime(Autobot):
    """Assign missions to registered specialists without doing their work."""

    name = "Optimus Prime"

    def __init__(self, registry: AutobotRegistry) -> None:
        self._registry = registry

    def execute(self, mission: Mission) -> Mission:
        """Route a mission to its assigned specialist and return its result."""

        specialist = self._registry.get(mission.assigned_to)
        mission.status = "Running"
        mission.started_at = datetime.now(timezone.utc)
        return specialist.execute(mission)
