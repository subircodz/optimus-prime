from src.version import VERSION


def test_requested_version_is_exactly_1_300():
    assert VERSION == "1.300"


def test_installed_package_metadata_matches_requested_version():
    from importlib.metadata import version

    assert version("optimus-prime") == "1.300"
