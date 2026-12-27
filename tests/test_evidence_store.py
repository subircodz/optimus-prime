from datetime import datetime, timezone
from dataclasses import replace
import sqlite3

import pytest

from src.models.diagnostic import Diagnostic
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


def make_diagnostic(observation_id):
    return Diagnostic(
        observation_id=observation_id,
        rule_id="HTTP-HEALTHY-001",
        category="http_healthy",
        severity="info",
        summary="The HTTP check completed without a recorded failure.",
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


def test_evidence_store_persists_diagnostics_with_observation_link():
    observation = make_observation()
    diagnostic = make_diagnostic(observation.id)

    with EvidenceStore(":memory:") as store:
        store.save_observation(observation)
        assert store.save_diagnostic(diagnostic) is True
        assert store.save_diagnostic(diagnostic) is False
        assert store.list_diagnostics(observation.id) == [diagnostic]


def test_evidence_store_rejects_orphan_diagnostic():
    diagnostic = make_diagnostic("missing-observation")

    with EvidenceStore(":memory:") as store:
        with pytest.raises(sqlite3.IntegrityError):
            store.save_diagnostic(diagnostic)


def test_evidence_store_round_trips_retry_history_and_idempotency_key():
    observation = Observation(
        target="https://example.com",
        check_type="http",
        outcome="failure",
        observed_at=datetime(2026, 1, 1, tzinfo=timezone.utc),
        error_kind="connect_error",
        attempts=3,
        retry_errors=("connect_error", "connect_error"),
        idempotency_key="batch-key-123",
    )

    with EvidenceStore(":memory:") as store:
        assert store.save_observation(observation) is True
        restored = store.get_observation_by_idempotency_key("batch-key-123")

    assert restored == observation


def test_evidence_store_enforces_idempotency_key_uniqueness():
    first = make_observation()
    second = make_observation()
    first = replace(first, idempotency_key="same-logical-check")
    second = replace(second, idempotency_key="same-logical-check")

    with EvidenceStore(":memory:") as store:
        assert store.save_observation(first) is True
        assert store.save_observation(second) is False
        assert store.get_observation_by_idempotency_key(
            "same-logical-check"
        ) == first


def test_evidence_store_claims_check_only_once_and_completes_it():
    with EvidenceStore(":memory:") as store:
        assert store.claim_check("claim-1", "owner-1") is True
        assert store.claim_check("claim-1", "owner-2") is False

        observation = make_observation()
        store.save_observation(observation)
        store.complete_check("claim-1", "owner-1", observation.id)

        assert store.claim_check("claim-1", "owner-3") is False
        assert store.get_observation(observation.id) == observation


def test_evidence_store_releases_unfinished_claim():
    with EvidenceStore(":memory:") as store:
        assert store.claim_check("claim-2", "owner-1") is True
        store.release_check("claim-2", "owner-1")
        assert store.claim_check("claim-2", "owner-2") is True


def test_stale_claim_owner_cannot_release_a_reclaimed_check():
    with EvidenceStore(":memory:") as store:
        assert store.claim_check("claim-3", "old-owner", lease_seconds=1) is True
        expired = "2000-01-01T00:00:00+00:00"
        with store._connection:
            store._connection.execute(
                "UPDATE check_claims SET lease_until = ? WHERE idempotency_key = ?",
                (expired, "claim-3"),
            )

        assert store.claim_check("claim-3", "new-owner") is True
        store.release_check("claim-3", "old-owner")
        assert store.claim_check("claim-3", "third-owner") is False

        observation = make_observation()
        store.save_observation(observation)
        with pytest.raises(RuntimeError, match="ownership was lost"):
            store.complete_check("claim-3", "old-owner", observation.id)
        store.complete_check("claim-3", "new-owner", observation.id)
