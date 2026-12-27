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
