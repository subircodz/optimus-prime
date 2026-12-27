from datetime import datetime, timezone

import pytest

from src.autobots.ratchet import Ratchet
from src.core.mission import Mission
from src.models.observation import Observation


def make_observation(outcome="success", status_code=200, error_kind=None):
    return Observation(
        target="https://example.com",
        check_type="http",
        outcome=outcome,
        observed_at=datetime(2026, 1, 1, tzinfo=timezone.utc),
        status_code=status_code,
        error_kind=error_kind,
    )


def test_ratchet_classifies_healthy_observation():
    observation = make_observation()
    diagnostic = Ratchet().diagnose(observation)

    assert diagnostic.category == "http_healthy"
    assert diagnostic.severity == "info"
    assert diagnostic.observation_id == observation.id


def test_ratchet_classifies_redirect_without_claiming_destination_checked():
    diagnostic = Ratchet().diagnose(make_observation(status_code=301))

    assert diagnostic.category == "redirect_response"
    assert "did not follow" in diagnostic.summary


def test_ratchet_classifies_server_error_without_claiming_root_cause():
    diagnostic = Ratchet().diagnose(
        make_observation(outcome="failure", status_code=503, error_kind="http_error")
    )

    assert diagnostic.category == "server_error_response"
    assert diagnostic.severity == "error"
    assert "cause is not established" in diagnostic.summary


@pytest.mark.parametrize(
    ("error_kind", "expected_category"),
    [
        ("timeout", "request_timeout"),
        ("connection_error", "connection_failure"),
        ("invalid_target", "target_rejected"),
        ("request_error", "transport_error"),
    ],
)
def test_ratchet_classifies_transport_and_policy_failures(
    error_kind,
    expected_category,
):
    diagnostic = Ratchet().diagnose(
        make_observation(outcome="failure", status_code=None, error_kind=error_kind)
    )

    assert diagnostic.category == expected_category


def test_ratchet_execute_requires_an_observation():
    mission = Mission(
        name="Technical diagnosis",
        assigned_to="Ratchet",
        target="https://example.com",
    )

    with pytest.raises(ValueError, match="requires an observation"):
        Ratchet().execute(mission)


def test_ratchet_execute_returns_diagnostic_linked_to_observation():
    observation = make_observation(outcome="failure", status_code=503, error_kind="http_error")
    mission = Mission(
        name="Technical diagnosis",
        assigned_to="Ratchet",
        target=observation.target,
        result={"observation": observation.to_dict()},
    )

    result = Ratchet().execute(mission)

    assert result.status == "Completed"
    assert result.result["diagnostic"]["observation_id"] == observation.id

def test_ratchet_does_not_misclassify_http_304_as_redirect():
    diagnostic = Ratchet().diagnose(make_observation(status_code=304))

    assert diagnostic.category == "http_healthy"
