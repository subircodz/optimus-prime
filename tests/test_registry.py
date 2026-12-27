import pytest

from src.core.registry import AutobotRegistry


class FakeAutobot:
    def __init__(self, name):
        self.name = name


def test_registry_finds_specialist_case_insensitively():
    bumblebee = FakeAutobot("Bumblebee")
    registry = AutobotRegistry([bumblebee])

    assert registry.get("bumblebee") is bumblebee


def test_registry_rejects_duplicate_specialist_names():
    with pytest.raises(ValueError, match="already registered"):
        AutobotRegistry([FakeAutobot("Jazz"), FakeAutobot("jazz")])


def test_registry_reports_missing_specialist():
    registry = AutobotRegistry()

    with pytest.raises(KeyError, match="No specialist named"):
        registry.get("Prowl")
