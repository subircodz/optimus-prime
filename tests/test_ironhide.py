from datetime import datetime, timezone

import pytest

from src.autobots.ironhide import Ironhide
from src.core.mission import Mission
from src.models.security_assessment import SecurityAssessment
from src.shared.target_validation import TargetResolutionError


def test_ironhide_approves_target_after_policy_passes():
    assessment = Ironhide(target_validator=lambda _: None).inspect(
        "https://example.com"
    )

    assert assessment.allowed is True
    assert assessment.rule_id == "TARGET-ALLOWED-001"
    assert "not a production-grade SSRF guarantee" in assessment.summary


def test_ironhide_blocks_target_rejected_by_policy():
    assessment = Ironhide(
        target_validator=lambda _: (_ for _ in ()).throw(ValueError("blocked"))
    ).inspect("http://127.0.0.1")

    assert assessment.allowed is False
    assert assessment.rule_id == "TARGET-BLOCKED-001"


def test_ironhide_redacts_credentials_and_query_values():
    assessment = Ironhide(
        target_validator=lambda _: (_ for _ in ()).throw(ValueError("blocked"))
    ).inspect("https://user:secret@example.com/check?token=private")

    assert "secret" not in assessment.target
    assert "private" not in assessment.target


def test_ironhide_execute_updates_mission():
    mission = Mission(
        name="Target safety check",
        assigned_to="Ironhide",
        target="https://example.com",
    )
    result = Ironhide(target_validator=lambda _: None).execute(mission)

    assert result.status == "Completed"
    assert result.result["security_assessment"]["allowed"] is True


def test_security_assessment_requires_timezone_aware_timestamp():
    with pytest.raises(ValueError, match="timezone-aware"):
        SecurityAssessment(
            target="https://example.com",
            allowed=True,
            rule_id="TARGET-ALLOWED-001",
            severity="info",
            summary="Allowed",
            checked_at=datetime(2026, 1, 1),
        )


def test_ironhide_retries_dns_resolution_then_allows_target():
    attempts = []
    delays = []

    def validator(_):
        attempts.append(1)
        if len(attempts) < 3:
            raise TargetResolutionError("temporary DNS failure")

    assessment = Ironhide(
        target_validator=validator,
        max_attempts=3,
        sleep=delays.append,
        jitter=lambda low, high: 0,
    ).inspect("https://example.com")

    assert assessment.allowed is True
    assert assessment.attempts == 3
    assert assessment.retry_errors == ("dns_error", "dns_error")
    assert len(delays) == 2


def test_ironhide_blocks_target_after_dns_retries_are_exhausted():
    assessment = Ironhide(
        target_validator=lambda _: (_ for _ in ()).throw(
            TargetResolutionError("temporary DNS failure")
        ),
        max_attempts=3,
        sleep=lambda _: None,
        jitter=lambda low, high: 0,
    ).inspect("https://example.com")

    assert assessment.allowed is False
    assert assessment.rule_id == "TARGET-DNS-001"
    assert assessment.attempts == 3
    assert assessment.retry_errors == ("dns_error", "dns_error")
    assert "No HTTP request was made" in assessment.summary
