from datetime import datetime, timezone

from src.commands import monitor as monitor_command
from src.models.observation import Observation


def test_monitor_command_routes_through_optimus_and_saves_evidence(monkeypatch):
    observed = Observation(
        id="observation-123",
        target="https://Example.com/Status",
        check_type="http",
        outcome="success",
        observed_at=datetime(2026, 1, 1, tzinfo=timezone.utc),
        duration_ms=23.4,
        status_code=200,
        final_url="https://Example.com/Status",
    )
    saved = []

    class FakeBumblebee:
        name = "Bumblebee"

        def __enter__(self):
            return self

        def __exit__(self, exc_type, exc_value, traceback):
            return None

        def execute(self, mission):
            mission.result = observed.to_dict()
            mission.status = "Completed"
            return mission

    class FakeEvidenceStore:
        def __enter__(self):
            return self

        def __exit__(self, exc_type, exc_value, traceback):
            return None

        def save_observation(self, observation):
            saved.append(observation)
            return True

        def save_diagnostic(self, diagnostic):
            return True

        def list_observations(self, target, limit):
            return [observed]

    monkeypatch.setattr(monitor_command, "Bumblebee", FakeBumblebee)
    monkeypatch.setattr(monitor_command, "EvidenceStore", FakeEvidenceStore)
    monkeypatch.setattr(monitor_command.speaker, "optimus", lambda message: None)
    monkeypatch.setattr(monitor_command.speaker, "bumblebee", lambda message: None)
    monkeypatch.setattr(monitor_command.speaker, "ratchet", lambda message: None)
    monkeypatch.setattr(monitor_command, "mission_report", lambda title: None)
    monkeypatch.setattr(monitor_command, "report", lambda items: None)

    assert monitor_command.execute(["https://Example.com/Status"]) is True
    assert saved == [observed]
