from datetime import timezone

from src.core.mission import Mission


def test_mission_creation_uses_utc_timestamp():
    mission = Mission(
        name="Website availability",
        assigned_to="Bumblebee",
        target="https://example.com",
    )

    assert mission.created_at.tzinfo == timezone.utc
    assert mission.started_at is None
    assert mission.completed_at is None
