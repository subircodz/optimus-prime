import pytest

from src.autobots.wheeljack import Wheeljack


def test_wheeljack_compares_recorded_benchmark_samples():
    result = Wheeljack().compare_benchmarks({
        "baseline": [100, 110, 90, 105],
        "candidate": [80, 85, 82, 90],
    })
    assert result["winner_by_latency"] == "candidate"
    assert result["candidates"][0]["median_ms"] == 83.5
    assert "No benchmark workload was executed by Wheeljack." in result["limitations"]


def test_wheeljack_rejects_invalid_samples():
    with pytest.raises(ValueError, match="finite and non-negative"):
        Wheeljack().compare_benchmarks({"bad": [10, float("nan")]})
    with pytest.raises(ValueError, match="no samples"):
        Wheeljack().compare_benchmarks({"empty": []})
