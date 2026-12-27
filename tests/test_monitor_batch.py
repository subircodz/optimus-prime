from openpyxl import load_workbook
from datetime import datetime, timezone
from threading import Lock

from src.commands import monitor_batch
from src.models.diagnostic import Diagnostic
from src.models.observation import Observation
from src.models.security_assessment import SecurityAssessment
from src.storage import EvidenceStore


def test_batch_monitor_is_bounded_and_idempotent(tmp_path, monkeypatch):
    targets_file = tmp_path / "targets.txt"
    targets_file.write_text(
        "https://Example.com\nhttps://example.com/\n"
        + "".join(
            f"https://site-{index}.example\n" for index in range(999)
        ),
        encoding="utf-8",
    )
    monkeypatch.setenv("OPTIMUS_DATA_DIR", str(tmp_path / "optimus-data"))

    calls = []
    call_lock = Lock()

    class FakeIronhide:
        name = "Ironhide"

        def execute(self, mission):
            assessment = SecurityAssessment(
                target=mission.target,
                allowed=True,
                rule_id="TARGET-ALLOWED-001",
                severity="info",
                summary="Approved",
            )
            mission.result = {"security_assessment": assessment.to_dict()}
            mission.status = "Completed"
            return mission

    class FakeBumblebee:
        name = "Bumblebee"

        def __init__(self, **kwargs):
            self.closed = False

        def __enter__(self):
            return self

        def __exit__(self, exc_type, exc_value, traceback):
            self.closed = True

        def execute(self, mission):
            with call_lock:
                calls.append(mission.target)
            observation = Observation(
                target=mission.target,
                check_type="http",
                outcome="success",
                observed_at=datetime.now(timezone.utc),
                status_code=200,
            )
            mission.result = observation.to_dict()
            mission.status = "Completed"
            return mission

    class FakeRatchet:
        name = "Ratchet"

        def execute(self, mission):
            observation = Observation.from_dict(mission.result["observation"])
            diagnostic = Diagnostic(
                observation_id=observation.id,
                rule_id="HTTP-HEALTHY-001",
                category="http_healthy",
                severity="info",
                summary="Healthy",
            )
            mission.result = {"diagnostic": diagnostic.to_dict()}
            mission.status = "Completed"
            return mission

    monkeypatch.setattr(monitor_batch, "Ironhide", FakeIronhide)
    monkeypatch.setattr(monitor_batch, "Bumblebee", FakeBumblebee)
    monkeypatch.setattr(monitor_batch, "Ratchet", FakeRatchet)
    monkeypatch.setattr(monitor_batch.speaker, "optimus", lambda message: None)
    monkeypatch.setattr(monitor_batch, "mission_report", lambda title: None)
    monkeypatch.setattr(monitor_batch, "report", lambda items: None)

    output_file = tmp_path / "batch-results.xlsx"
    args = [
        str(targets_file),
        "--workers",
        "50",
        "--output",
        str(output_file),
    ]
    assert monitor_batch.execute(args) is True
    assert len(calls) == 1000
    workbook = load_workbook(output_file, read_only=True)
    assert workbook["Summary"]["B2"].value == 1000
    assert workbook["Failed Websites"].max_row == 1
    workbook.close()

    # The same logical input gets the same default batch ID and is not rechecked.
    assert monitor_batch.execute(args) is True
    assert len(calls) == 1000

    with EvidenceStore(tmp_path / "optimus-data" / "evidence.sqlite3") as store:
        observations = store.list_observations(limit=1000)

    assert len(observations) == 1000
    assert all(item.idempotency_key for item in observations)
