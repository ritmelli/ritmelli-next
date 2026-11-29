from dataclasses import FrozenInstanceError

import pytest

from ritmelli.kernel import Event
from ritmelli.sources.effects import (
    Hit,
    Resolve,
    Resolved,
    ResolveFailed,
    SearchFailed,
    SearchTracks,
    TracksFound,
)
from ritmelli.sources.mock import resolve, search_tracks


def test_the_mock_resolves_a_track_to_memory_and_refuses_mock_refuse() -> None:
    one, refuse = Resolve("mock:one"), Resolve("mock:refuse")
    events: list[Event] = []
    resolve(one, events.append)
    resolve(refuse, events.append)
    assert events == [
        Resolved(one, "memory:mock:one"),
        ResolveFailed(refuse, "mock refused"),
    ]


def hit(ref: str, title: str) -> Hit:
    return Hit(ref, title, 180.0, "Mock", None)


def test_the_mock_finds_the_titles_holding_the_text_in_any_case_from_start() -> None:
    o, e = SearchTracks("o", 2, 0), SearchTracks("E", 20, 1)
    our, past = SearchTracks("our", 5, 0), SearchTracks("one", 20, 180)
    events: list[Event] = []
    for effect in (o, e, our, past):
        search_tracks(effect, events.append)
    assert events == [
        TracksFound(o, (hit("mock:one", "One"), hit("mock:two", "Two"))),
        TracksFound(e, (hit("mock:three", "Three"), hit("mock:five", "Five"))),
        TracksFound(our, (hit("mock:four", "Four"),)),
        TracksFound(past, ()),
    ]


def test_the_mock_search_fails_for_mock_fail() -> None:
    fail = SearchTracks("mock:fail", 8, 0)
    events: list[Event] = []
    search_tracks(fail, events.append)
    assert events == [SearchFailed(fail, "mock failed")]


def test_a_hit_is_frozen() -> None:
    with pytest.raises(FrozenInstanceError):
        delattr(hit("mock:one", "One"), "ref")
