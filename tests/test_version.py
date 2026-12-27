from src.version import VERSION


def test_requested_version_is_exactly_1_300():
    assert VERSION == "1.300"
