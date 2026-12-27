from src.commands.team import execute


def test_team_command_lists_all_eight_implemented_core_autobots(capsys):
    assert execute([]) is True
    output = capsys.readouterr().out
    for name in (
        "Optimus Prime",
        "Ironhide",
        "Bumblebee",
        "Ratchet",
        "Jazz",
        "Prowl",
        "Wheeljack",
        "Perceptor",
    ):
        assert name in output
    assert "PLANNED" not in output
    assert "Wheeljack" in output and "ACTIVE" in output
    assert "Perceptor" in output and "ACTIVE" in output
