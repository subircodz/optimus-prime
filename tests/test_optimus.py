from src.autobots.base import Autobot
from src.autobots.optimus.coordinator import OptimusPrime
from src.core.mission import Mission
from src.core.registry import AutobotRegistry


class FakeSpecialist(Autobot):
    name = "Bumblebee"

    def execute(self, mission):
        mission.result = {"outcome": "success", "status_code": 200}
        mission.status = "Completed"
        return mission


def test_optimus_delegates_mission_to_assigned_specialist():
    specialist = FakeSpecialist()
    commander = OptimusPrime(AutobotRegistry([specialist]))
    mission = Mission(
        name="Website availability",
        assigned_to="Bumblebee",
        target="https://example.com",
    )

    result = commander.execute(mission)

    assert result.status == "Completed"
    assert result.result["status_code"] == 200
    assert result.started_at is not None


def test_optimus_execute_many_preserves_order_and_completes_all_missions():
    missions = [
        Mission(
            name=f"Check {index}",
            assigned_to="Bumblebee",
            target=f"https://site-{index}.example",
        )
        for index in range(15)
    ]
    commander = OptimusPrime(AutobotRegistry([FakeSpecialist()]))

    results = commander.execute_many(missions, max_workers=4)

    assert len(results) == 15
    assert [item.target for item in results] == [
        f"https://site-{index}.example" for index in range(15)
    ]
    assert all(item.status == "Completed" for item in results)


def test_optimus_execute_many_rejects_unbounded_worker_count():
    import pytest

    commander = OptimusPrime(AutobotRegistry([FakeSpecialist()]))

    with pytest.raises(ValueError, match="between 1 and 200"):
        commander.execute_many([], max_workers=201)
