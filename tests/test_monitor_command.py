from datetime import datetime, timezone

from src.commands import monitor as monitor_command
from src.models.observation import Observation
from src.models.security_assessment import SecurityAssessment


def make_security_assessment(allowed=True):
    return SecurityAssessment(
        target="https://Example.com/Status",
        allowed=allowed,
        rule_id="TARGET-ALLOWED-001" if allowed else "TARGET-BLOCKED-001",
        severity="info" if allowed else "warning",
        summary="Approved" if allowed else "Blocked by policy",
    )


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

    class FakeIronhide:
        name = "Ironhide"

        def execute(self, mission):
            mission.result = {
                "security_assessment": make_security_assessment().to_dict()
            }
            mission.status = "Completed"
            return mission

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

    monkeypatch.setattr(monitor_command, "Ironhide", FakeIronhide)
    monkeypatch.setattr(monitor_command, "Bumblebee", FakeBumblebee)
    monkeypatch.setattr(monitor_command, "EvidenceStore", FakeEvidenceStore)
    monkeypatch.setattr(monitor_command.speaker, "optimus", lambda message: None)
    monkeypatch.setattr(monitor_command.speaker, "ironhide", lambda message: None)
    monkeypatch.setattr(monitor_command.speaker, "bumblebee", lambda message: None)
    monkeypatch.setattr(monitor_command.speaker, "ratchet", lambda message: None)
    monkeypatch.setattr(monitor_command, "mission_report", lambda title: None)
    monkeypatch.setattr(monitor_command, "report", lambda items: None)

    assert monitor_command.execute(["https://Example.com/Status"]) is True
    assert saved == [observed]


def test_monitor_command_stops_when_ironhide_blocks_target(monkeypatch):
    class FakeIronhide:
        name = "Ironhide"

        def execute(self, mission):
            mission.result = {
                "security_assessment": make_security_assessment(False).to_dict()
            }
            mission.status = "Rejected"
            return mission

    class FakeBumblebee:
        name = "Bumblebee"

        def __enter__(self):
            return self

        def __exit__(self, exc_type, exc_value, traceback):
            return None

        def execute(self, mission):
            raise AssertionError("Bumblebee must not run after a security rejection")

    reports = []
    monkeypatch.setattr(monitor_command, "Ironhide", FakeIronhide)
    monkeypatch.setattr(monitor_command, "Bumblebee", FakeBumblebee)
    monkeypatch.setattr(monitor_command.speaker, "optimus", lambda message: None)
    monkeypatch.setattr(monitor_command.speaker, "ironhide", lambda message: None)
    monkeypatch.setattr(monitor_command, "mission_report", lambda title: None)
    monkeypatch.setattr(monitor_command, "report", lambda items: reports.append(items))

    assert monitor_command.execute(["http://127.0.0.1"]) is True
    assert reports[0]["Security Gate"] == "Blocked"
