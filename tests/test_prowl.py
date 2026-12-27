from datetime import datetime, timedelta, timezone

import pytest

from src.autobots.prowl import Prowl
from src.core.mission import Mission
from src.models.observation import Observation


def make_observation(
    target,
    seconds,
    outcome="failure",
    error_kind="timeout",
):
    return Observation(
        target=target,
        check_type="http",
        outcome=outcome,
        observed_at=datetime(2026, 1, 1, tzinfo=timezone.utc)
        + timedelta(seconds=seconds),
        error_kind=error_kind,
    )


def test_prowl_ignores_successful_observations():
    observations = [
        make_observation("https://a.example", 0, outcome="success", error_kind=None)
    ]

    assert Prowl().analyze(observations) == []


def test_prowl_groups_failures_within_time_window_across_targets():
    observations = [
        make_observation("https://a.example", 0),
        make_observation("https://b.example", 120),
    ]

    incidents = Prowl().analyze(observations)

    assert len(incidents) == 1
    assert incidents[0].affected_targets == (
        "https://a.example",
        "https://b.example",
    )
    assert incidents[0].correlation_rule == "TIME-WINDOW-MULTI-TARGET"
    assert incidents[0].hypothesis_status == "unverified"
    assert "does not establish causation" in incidents[0].hypothesis
    assert len(incidents[0].timeline) == 2


def test_prowl_separates_failures_outside_time_window():
    observations = [
        make_observation("https://a.example", 0),
        make_observation("https://b.example", 600),
    ]

    assert len(Prowl().analyze(observations)) == 2


def test_prowl_groups_repeated_failures_for_one_target():
    observations = [
        make_observation("https://a.example", 0),
        make_observation("https://a.example", 30),
    ]

    incident = Prowl().analyze(observations)[0]

    assert incident.correlation_rule == "TIME-WINDOW-SINGLE-TARGET"
    assert incident.affected_targets == ("https://a.example",)


def test_prowl_rejects_negative_window():
    with pytest.raises(ValueError, match="cannot be negative"):
        Prowl().analyze([], window_seconds=-1)


def test_prowl_execute_uses_observation_evidence():
    observations = [
        make_observation("https://a.example", 0),
        make_observation("https://b.example", 60),
    ]
    mission = Mission(
        name="Incident analysis",
        assigned_to="Prowl",
        target="multiple",
        result={"observations": [item.to_dict() for item in observations]},
    )

    result = Prowl().execute(mission)

    assert result.status == "Completed"
    assert result.result["incident_count"] == 1
    assert result.result["incidents"][0]["observation_ids"] == [
        item.id for item in observations
    ]


def test_prowl_execute_rejects_missing_observation_list():
    mission = Mission(
        name="Incident analysis",
        assigned_to="Prowl",
        target="multiple",
    )

    with pytest.raises(ValueError, match="observations list"):
        Prowl().execute(mission)

def test_prowl_does_not_chain_failures_beyond_first_event_window():
    observations = [
        make_observation("https://a.example", 0),
        make_observation("https://b.example", 240),
        make_observation("https://c.example", 480),
    ]

    incidents = Prowl().analyze(observations, window_seconds=300)

    assert len(incidents) == 2
