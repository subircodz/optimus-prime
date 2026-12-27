from src.core.mission_dispatcher import MissionDispatcher


def test_dispatcher_preserves_case_in_url_arguments(monkeypatch):
    received = []

    def fake_monitor(arguments):
        received.extend(arguments)
        return True

    monkeypatch.setattr(
        "src.core.mission_dispatcher.monitor",
        fake_monitor,
    )
    dispatcher = MissionDispatcher()

    assert dispatcher.dispatch(
        "MoNiToR https://Example.com/CaseSensitive?Token=ABC"
    ) is True
    assert received == ["https://Example.com/CaseSensitive?Token=ABC"]


def test_dispatcher_routes_team_and_jazz_investigation(monkeypatch):
    received = []

    def fake_team(arguments):
        received.append(("team", arguments))
        return True

    def fake_investigate(arguments):
        received.append(("investigate", arguments))
        return True

    monkeypatch.setattr("src.core.mission_dispatcher.team", fake_team)
    monkeypatch.setattr("src.core.mission_dispatcher.investigate", fake_investigate)
    dispatcher = MissionDispatcher()

    assert dispatcher.dispatch("team") is True
    assert dispatcher.dispatch("investigate https://example.com") is True
    assert received == [
        ("team", []),
        ("investigate", ["https://example.com"]),
    ]
