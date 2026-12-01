from dataclasses import FrozenInstanceError

import pytest

from ritmelli.kernel.codec import Json
from ritmelli.storage import disk


def test_version_1_with_its_lists_comes_back_whole() -> None:
    data: Json = {"version": 1, "records": [], "imported": [], "more": {"a": 1}}
    found = disk.versioned(data, 1, {"records": list, "imported": list})
    assert found == data


def test_a_newer_version_is_unreadable_and_says_which() -> None:
    data: Json = {"version": 2, "values": {}}
    found = disk.versioned(data, 1, {"values": dict})
    assert found == disk.Unreadable("its version 2 is newer than 1")


def test_a_version_that_is_not_a_whole_number_from_1_is_unreadable() -> None:
    reason = "it has no version that is a whole number from 1"
    for version in (True, 0, "1"):
        data: Json = {"version": version, "phones": []}
        found = disk.versioned(data, 1, {"phones": list})
        assert found == disk.Unreadable(reason), version


def test_a_missing_list_and_a_list_of_another_type_are_unreadable() -> None:
    missing = disk.versioned({"version": 1}, 1, {"values": dict})
    other = disk.versioned({"version": 1, "values": []}, 1, {"values": dict})
    assert missing == disk.Unreadable("it has no values")
    assert other == disk.Unreadable("its values is not a dict")


def test_a_list_or_null_in_place_of_the_object_is_unreadable() -> None:
    others: tuple[Json, ...] = ([], None)
    for data in others:
        found = disk.versioned(data, 1, {"records": list})
        assert found == disk.Unreadable("it is not a JSON object"), data


def test_an_unreadable_is_frozen() -> None:
    with pytest.raises(FrozenInstanceError):
        delattr(disk.Unreadable("it is not a JSON object"), "reason")
