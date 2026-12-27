from datetime import datetime, timezone

import pytest

from src.autobots.ironhide import Ironhide
from src.core.mission import Mission
from src.models.security_assessment import SecurityAssessment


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
