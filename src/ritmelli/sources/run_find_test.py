import sys
from dataclasses import asdict
from importlib.machinery import ModuleSpec
from types import ModuleType
from typing import Any

import pytest

from ritmelli.kernel import Event
from ritmelli.sources import children, run
from ritmelli.sources.children import SourceFailed
from ritmelli.sources.effects import (
    AlbumTrack,
    AlbumTrackFound,
    FindAlbumTrack,
    FindSimilar,
    FindSongs,
    Hit,
    Similar,
    SimilarFailed,
    SimilarFound,
    SongsFailed,
    SongsFound,
)

HIT = Hit("planted:abcdefghijk", "Paper Moons", 186.0, "Lumen Vale", None)
SENT = asdict(HIT)
LATE = SourceFailed("the planted source quit without an answer")


def plant_once(monkeypatch: pytest.MonkeyPatch) -> list[tuple[Any, ...]]:
    source = ModuleType("ritmelli.sources.planted.source")
    source.__spec__ = ModuleSpec(source.__name__, None)
    monkeypatch.setitem(sys.modules, source.__name__, source)
    monkeypatch.setattr(run, "downloads", None)
    calls: list[tuple[Any, ...]] = []

    def once(*call: Any) -> None:
        calls.append(call)

    monkeypatch.setattr(children, "once", once)
    return calls


def test_songs_ask_the_live_youtube_child_for_4_s(
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    asked: list[tuple[Any, ...]] = []
    missed = SourceFailed("the youtube source didn't answer in 4 s")
    answers = iter([[SENT], missed])

    def ask(*call: Any) -> Any:
        asked.append(call)
        if isinstance(answer := next(answers), SourceFailed):
            raise answer
        return answer

    monkeypatch.setattr(children, "ask", ask)
    effect = FindSongs("paper moons", 3)
    events: list[Event] = []
    run.find_songs(effect, events.append)
    run.find_songs(effect, events.append)
    sent = {"op": "songs", "text": "paper moons", "count": 3}
    assert asked == [("youtube", sent, 4.0)] * 2
    assert events == [SongsFound(effect, (HIT,)), SongsFailed(effect, str(missed))]


def test_similar_tracks_come_from_a_one_shot_child_after_the_executor_returns(
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    onced = plant_once(monkeypatch)
    effect = FindSimilar("planted:abcdefghijk", 50, 60.0, 600.0)
    events: list[Event] = []
    run.find_similar(effect, events.append)
    run.find_similar(effect, events.append)
    assert events == []
    (name, request, timeout, _, done), (*_, failed) = onced
    window = {"count": 50, "shortest": 60.0, "longest": 600.0}
    sent = {"op": "similar", "target": "abcdefghijk"} | window
    assert (name, request, timeout) == ("planted", sent, 30.0)
    done([{"hit": SENT, "kind": "song"}])
    failed(LATE)
    assert events == [
        SimilarFound(effect, (Similar(HIT, "song"),)),
        SimilarFailed(effect, str(LATE)),
    ]


def test_an_album_track_comes_with_its_duration_or_none_after_the_executor_returns(
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    onced = plant_once(monkeypatch)
    effect = FindAlbumTrack(HIT, "video")
    events: list[Event] = []
    run.find_album_track(effect, events.append)
    run.find_album_track(effect, events.append)
    assert events == []
    (name, request, timeout, _, done), (*_, none) = onced
    sent = {"op": "album_track", "hit": SENT, "kind": "video"}
    assert (name, request, timeout) == ("planted", sent, 30.0)
    track = AlbumTrack("youtube:bcdefghijkl", "Paper Moons", "Lumen Vale", None, 180.0)
    done(asdict(track))
    none(None)
    assert events == [AlbumTrackFound(effect, track), AlbumTrackFound(effect, None)]


def test_a_ref_whose_prefix_has_no_source_fails_without_a_child(
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    onced = plant_once(monkeypatch)
    effect = FindSimilar("mock:x", 50, 60.0, 600.0)
    events: list[Event] = []
    run.find_similar(effect, events.append)
    assert events == [SimilarFailed(effect, "no source for mock")]
    assert onced == []
