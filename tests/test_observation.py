from datetime import datetime, timezone

import pytest

from src.models.observation import Observation


def test_observation_serializes_timestamp_as_utc_and_has_unique_id():
    value = Observation(
        target="https://example.com",
        check_type="http",
        outcome="success",
        observed_at=datetime(2026, 1, 1, tzinfo=timezone.utc),
        duration_ms=12.5,
        status_code=200,
    )
    second = Observation(
        target="https://example.com",
        check_type="http",
        outcome="success",
        observed_at=datetime(2026, 1, 1, tzinfo=timezone.utc),
    )

    assert value.to_dict()["observed_at"] == "2026-01-01T00:00:00+00:00"
    assert value.to_dict()["status_code"] == 200
    assert value.id != second.id
    assert value.to_dict()["id"] == value.id


def test_observation_rejects_naive_datetime():
    with pytest.raises(ValueError, match="timezone-aware"):
        Observation(
            target="https://example.com",
            check_type="http",
            outcome="success",
            observed_at=datetime(2026, 1, 1),
        )


def test_observation_rejects_negative_duration():
    with pytest.raises(ValueError, match="negative"):
        Observation(
            target="https://example.com",
            check_type="http",
            outcome="success",
            observed_at=datetime.now(timezone.utc),
            duration_ms=-1,
        )

def test_observation_round_trips_through_dictionary():
    original = Observation(
        target="https://example.com",
        check_type="http",
        outcome="success",
        observed_at=datetime(2026, 1, 1, tzinfo=timezone.utc),
        duration_ms=18.0,
        status_code=200,
    )

    restored = Observation.from_dict(original.to_dict())

    assert restored == original
