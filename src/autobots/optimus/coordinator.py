"""Optimus Prime: mission coordination and bounded batch delegation."""

from concurrent.futures import FIRST_COMPLETED, Future, ThreadPoolExecutor, wait
from datetime import datetime, timezone
from typing import Iterable

from src.autobots.base import Autobot
from src.core.mission import Mission
from src.core.registry import AutobotRegistry


class OptimusPrime(Autobot):
    """Assign missions to registered specialists without doing their work."""

    name = "Optimus Prime"
    MAX_BATCH_WORKERS = 200

    def __init__(self, registry: AutobotRegistry) -> None:
        self._registry = registry

    def execute(self, mission: Mission) -> Mission:
        """Route one mission to its assigned specialist."""

        specialist = self._registry.get(mission.assigned_to)
        mission.status = "Running"
        mission.started_at = datetime.now(timezone.utc)
        return specialist.execute(mission)

    def execute_many(
        self,
        missions: Iterable[Mission],
        max_workers: int = 50,
    ) -> list[Mission]:
        """Delegate many independent missions with bounded pending work.

        Results preserve input order. At most two missions per worker are
        submitted at once, preventing an unbounded future queue.
        """

        if max_workers < 1 or max_workers > self.MAX_BATCH_WORKERS:
            raise ValueError(
                f"max_workers must be between 1 and {self.MAX_BATCH_WORKERS}"
            )

        mission_list = list(missions)
        if not mission_list:
            return []

        results: list[Mission | None] = [None] * len(mission_list)
        mission_iter = iter(enumerate(mission_list))
        pending: dict[Future[Mission], int] = {}

        with ThreadPoolExecutor(
            max_workers=max_workers,
            thread_name_prefix="optimus-mission",
        ) as executor:
            def fill_queue() -> None:
                while len(pending) < max_workers * 2:
                    try:
                        index, mission = next(mission_iter)
                    except StopIteration:
                        break
                    pending[executor.submit(self.execute, mission)] = index

            fill_queue()
            while pending:
                completed, _ = wait(pending, return_when=FIRST_COMPLETED)
                for future in completed:
                    index = pending.pop(future)
                    results[index] = future.result()
                fill_queue()

        return [mission for mission in results if mission is not None]
