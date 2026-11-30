from dataclasses import FrozenInstanceError

import pytest

from ritmelli.features.library.state import Record
from ritmelli.kernel import Event
from ritmelli.storage.effects import (
    AudioFile,
    AudioFound,
    AudioMissing,
    AudioReleased,
    DeleteAudio,
    FindAudio,
    SavePhones,
    SaveSettings,
    SaveShelf,
)
from ritmelli.storage.mock import (
    audio_released,
    delete_audio,
    deleted,
    find_audio,
    phones,
    released,
    save_phones,
    save_settings,
    save_shelf,
    saved,
    shelves,
)


@pytest.fixture(autouse=True)
def empty_memory() -> None:
    for kept in (saved, shelves, deleted, released, phones):
        kept.clear()


def test_the_mock_keeps_the_value_by_its_name_and_emits_nothing() -> None:
    events: list[Event] = []
    save_settings(SaveSettings("mix.volume", 0.7), events.append)
    assert (saved, events) == ({"mix.volume": 0.7}, [])


def test_the_mock_keeps_each_shelf_with_its_new_files_and_emits_nothing() -> None:
    record = Record(
        "fixture0001", "One", 180.0, None, None, None, "2000-01-01T00:00:00"
    )
    shelf = SaveShelf((record,), files=(AudioFile("fixture0001", "fixture0001.webm"),))
    events: list[Event] = []
    save_shelf(shelf, events.append)
    assert (shelves, events) == ([shelf], [])


def test_an_audio_file_is_frozen() -> None:
    with pytest.raises(FrozenInstanceError):
        delattr(AudioFile("fixture0001", "fixture0001.webm"), "name")


def test_the_mock_keeps_each_list_of_phones_and_emits_nothing() -> None:
    events: list[Event] = []
    save_phones(SavePhones(()), events.append)
    assert (phones, events) == ([SavePhones(())], [])


def test_the_mock_keeps_each_delete_and_each_release_and_emits_nothing() -> None:
    delete = DeleteAudio("fixture0001", in_use=True)
    release = AudioReleased("memory:shelf:fixture0001")
    events: list[Event] = []
    delete_audio(delete, events.append)
    audio_released(release, events.append)
    assert (deleted, released, events) == ([delete], [release], [])


def test_the_mock_finds_the_audio_of_a_record_and_misses_mock_missing() -> None:
    found, missing = FindAudio("fixture0001"), FindAudio("mock:missing")
    events: list[Event] = []
    find_audio(found, events.append)
    find_audio(missing, events.append)
    assert events == [
        AudioFound(found, "memory:shelf:fixture0001"),
        AudioMissing(missing),
    ]
