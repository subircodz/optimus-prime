from src.commands.team import execute


def test_team_command_lists_all_core_autobots_and_roles(capsys):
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
    assert "PLANNED" in output
