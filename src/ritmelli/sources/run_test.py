import sys
from collections.abc import Mapping
from importlib.machinery import ModuleSpec
from types import ModuleType
from typing import Any

import pytest

from ritmelli.kernel import Event
from ritmelli.sources import children, run
from ritmelli.sources.children import SourceFailed
from ritmelli.sources.effects import (
    FindSongs,
    Hit,
    Resolve,
    Resolved,
    ResolveFailed,
    SearchFailed,
    SearchTracks,
    SongsFailed,
    TracksFound,
    WarmSources,
)

STREAM = "https://stream.invalid/abcdefghijk"
THUMB = "https://i.ytimg.com/vi/abcdefghijk/mqdefault.jpg"
NOT_STARTED = "the planted source could not start"

Asked = list[tuple[str, dict[str, Any], float]]


def plant_ask(monkeypatch: pytest.MonkeyPatch, answer: object) -> Asked:
    asked: Asked = []

    def planted(name: str, request: Mapping[str, Any], timeout: float) -> object:
        asked.append((name, dict(request), timeout))
        if isinstance(answer, Exception):
            raise answer
        return answer

    monkeypatch.setattr(children, "ask", planted)
    return asked


def resolved(ref: str) -> tuple[Resolve, list[Event]]:
    effect = Resolve(ref)
    events: list[Event] = []
    run.resolve(effect, events.append)
    return effect, events


def searched() -> tuple[SearchTracks, list[Event]]:
    effect = SearchTracks("paper moons", 2, 4)
    events: list[Event] = []
    run.search_tracks(effect, events.append)
    return effect, events


def plant_source(monkeypatch: pytest.MonkeyPatch) -> None:
    source = ModuleType("ritmelli.sources.planted.source")
    source.__spec__ = ModuleSpec(source.__name__, None)
    monkeypatch.setitem(sys.modules, source.__name__, source)


def test_a_ref_of_a_source_asks_its_child_for_the_stream_for_15_s(
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    plant_source(monkeypatch)
    found = {"stream": STREAM, "id": "1234567890", "duration": 213.0}
    asked = plant_ask(monkeypatch, found)
    effect, events = resolved("planted:abcdefghijk")
    assert events == [Resolved(effect, STREAM, "1234567890", 213.0)]
    assert asked == [("planted", {"op": "resolve", "target": "abcdefghijk"}, 15.0)]


def test_a_prefix_with_no_source_fails_with_the_reason_and_asks_no_child(
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    asked = plant_ask(monkeypatch, {"stream": STREAM})
    effect, events = resolved("mock:x")
    assert events == [ResolveFailed(effect, "no source for mock")]
    assert asked == []


def test_the_hits_of_a_search_come_back_as_hits_after_asking_youtube_for_25_s(
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    hit = {"ref": "youtube:abcdefghijk", "title": "Paper Moons", "thumb": THUMB}
    asked = plant_ask(monkeypatch, [hit | {"duration": 186.0, "channel": "Lumen Vale"}])
    effect, events = searched()
    found = Hit("youtube:abcdefghijk", "Paper Moons", 186.0, "Lumen Vale", THUMB)
    assert events == [TracksFound(effect, (found,))]
    request = {"op": "search", "text": "paper moons", "count": 2, "start": 4}
    assert asked == [("youtube", request, 25.0)]


def test_a_failure_of_the_child_gives_its_reason_to_a_search_and_to_a_resolve(
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    plant_source(monkeypatch)
    plant_ask(monkeypatch, SourceFailed("Sign in to confirm you're not a bot"))
    search, found = searched()
    resolve, failed = resolved("planted:abcdefghijk")
    assert found == [SearchFailed(search, "Sign in to confirm you're not a bot")]
    assert failed == [ResolveFailed(resolve, "Sign in to confirm you're not a bot")]


def test_a_child_that_cannot_start_fails_a_resolve_a_search_and_the_songs(
    monkeypatch: pytest.MonkeyPatch, capsys: pytest.CaptureFixture[str]
) -> None:
    plant_source(monkeypatch)
    plant_ask(monkeypatch, OSError(NOT_STARTED))
    resolve, failed = resolved("planted:abcdefghijk")
    search, found = searched()
    songs = FindSongs("paper moons", 3)
    sung: list[Event] = []
    run.find_songs(songs, sung.append)
    assert failed == [ResolveFailed(resolve, NOT_STARTED)]
    assert found == [SearchFailed(search, NOT_STARTED)]
    assert sung == [SongsFailed(songs, NOT_STARTED)]
    assert capsys.readouterr().err.splitlines() == [
        f"stream: couldn't resolve planted:abcdefghijk: {NOT_STARTED}"
    ]


def test_warming_the_sources_warms_the_youtube_children(
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    warmed: list[str] = []
    monkeypatch.setattr(children, "warm", warmed.append)
    events: list[Event] = []
    run.warm_sources(WarmSources(), events.append)
    assert (warmed, events) == (["youtube"], [])
