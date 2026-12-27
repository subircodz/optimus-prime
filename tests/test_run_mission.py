from datetime import datetime, timezone

from src.commands.run_mission import _redact_metrics, _safe_evidence
from src.core.mission_dispatcher import MissionDispatcher
from src.models.observation import Observation


def test_run_command_is_registered_as_the_single_mission_entrypoint(monkeypatch):
    received = []

    def fake_run(arguments):
        received.append(arguments)
        return True

    monkeypatch.setattr("src.core.mission_dispatcher.run_mission", fake_run)
    assert MissionDispatcher().dispatch('run "my targets.txt" --workers 5')
    assert received == [["my targets.txt", "--workers", "5"]]


def test_mission_evidence_redacts_url_path_and_query():
    observation = Observation(
        target="https://example.com/private/path?token=do-not-send",
        check_type="http", outcome="failure",
        observed_at=datetime.now(timezone.utc), status_code=503,
        error_kind="http_5xx", attempts=2, retry_errors=("http_503",),
    )
    evidence = _safe_evidence([observation])
    assert evidence[0]["host"] == "example.com"
    assert "private" not in str(evidence)
    assert "token" not in str(evidence)
    assert "do-not-send" not in str(evidence)


def test_perceptor_anomaly_targets_are_redacted():
    metrics = {"latency_anomalies": [{
        "target": "https://example.com/private?secret=abc",
        "duration_ms": 900,
    }]}
    result = _redact_metrics(metrics)
    assert result["latency_anomalies"][0]["target"] == "example.com"
    assert "secret" not in str(result)


def test_help_contains_every_operational_command(capsys):
    from src.commands.help import execute

    assert execute([]) is True
    output = capsys.readouterr().out
    for command in (
        "run <file>", "monitor <url>", "monitor-batch <file>",
        "investigate <url>", "history [url]", "incidents",
        "perceptor <observations.json>", "wheeljack <benchmarks.json>",
        "ai-review <evidence.json>", "team", "status", "version",
        "clear", "help", "exit / quit",
    ):
        assert command in output


def test_batch_progress_tracks_real_completions_and_preserves_order(capsys):
    from src.commands.monitor_batch import _execute_with_progress
    from src.core.mission import Mission

    class FakeOptimus:
        def execute(self, mission):
            return mission

    missions = [
        Mission(name=f"check-{index}", assigned_to="Bumblebee", target=f"https://site-{index}.example")
        for index in range(3)
    ]
    results = _execute_with_progress(
        FakeOptimus(), missions, max_workers=2, stage="BUMBLEBEE", color=""
    )

    assert [item.name for item in results] == [item.name for item in missions]
    output = capsys.readouterr().out
    assert "BUMBLEBEE" in output
    assert "3/3" in output
    assert "100.0%" in output
