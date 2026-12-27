from datetime import datetime, timezone

import pytest

from src.models.observation import Observation
from src.storage.evidence_store import EvidenceStore


def make_observation(target="https://example.com", second=0):
    return Observation(
        target=target,
        check_type="http",
        outcome="success",
        observed_at=datetime(2026, 1, 1, 0, 0, second, tzinfo=timezone.utc),
        duration_ms=10.0 + second,
        status_code=200,
    )


def test_evidence_store_saves_and_retrieves_observation(tmp_path):
    database = tmp_path / "data" / "evidence.sqlite3"
    observation = make_observation()

    with EvidenceStore(database) as store:
        assert store.save_observation(observation) is True
        restored = store.get_observation(observation.id)

    assert restored == observation


def test_evidence_store_ignores_duplicate_observation_ids():
    observation = make_observation()

    with EvidenceStore(":memory:") as store:
        assert store.save_observation(observation) is True
        assert store.save_observation(observation) is False
        assert len(store.list_observations()) == 1


def test_evidence_store_lists_newest_first_and_filters_target():
    with EvidenceStore(":memory:") as store:
        older = make_observation(second=1)
        newer = make_observation(second=2)
        other = make_observation(target="https://other.example", second=3)

        store.save_observation(older)
        store.save_observation(newer)
        store.save_observation(other)

        assert store.list_observations(limit=2) == [other, newer]
        assert store.list_observations(target="https://example.com") == [
            newer,
            older,
        ]


def test_evidence_store_rejects_invalid_limit():
    with EvidenceStore(":memory:") as store:
        with pytest.raises(ValueError, match="at least 1"):
            store.list_observations(limit=0)


def test_evidence_store_uses_parameterized_target_filter():
    with EvidenceStore(":memory:") as store:
        observation = make_observation(target="https://example.com' OR 1=1 --")
        store.save_observation(observation)

        assert store.list_observations(
            target="https://example.com' OR 1=1 --"
        ) == [observation]
        assert store.list_observations(target="https://example.com") == []
