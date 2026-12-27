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
