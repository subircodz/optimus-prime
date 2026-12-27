from datetime import datetime, timezone

from src.autobots.perceptor import Perceptor
from src.models.observation import Observation


def observation(duration, outcome="success", error_kind=None):
    return Observation(
        target="https://example.test",
        check_type="http",
        outcome=outcome,
        observed_at=datetime(2026, 1, 1, tzinfo=timezone.utc),
        duration_ms=duration,
        error_kind=error_kind,
    )


def test_perceptor_reports_rates_and_latency_outlier():
    items = [
        observation(100),
        observation(110),
        observation(105),
        observation(1000),
        observation(None, "failure", "timeout"),
    ]
    result = Perceptor().analyze(items)
    assert result["observation_count"] == 5
    assert result["success_rate_percent"] == 80.0
    assert result["failure_rate_percent"] == 20.0
    assert result["failures_by_error_kind"] == {"timeout": 1}
    assert len(result["latency_anomalies"]) == 1
    assert result["latency_anomalies"][0]["duration_ms"] == 1000


def test_perceptor_handles_empty_window():
    result = Perceptor().analyze([])
    assert result["observation_count"] == 0
    assert result["success_rate_percent"] is None
    assert result["latency"]["median_ms"] is None
