from collections import deque
from dataclasses import asdict
from typing import Any

import pytest

from ritmelli.kernel import Event
from ritmelli.sources import children, run
from ritmelli.sources.children import SourceFailed
from ritmelli.sources.effects import (
    AlbumTrack,
    AlbumTrackFailed,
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
from ritmelli.sources.run_test import NOT_STARTED, plant_source

HIT = Hit("planted:abcdefghijk", "Paper Moons", 186.0, "Lumen Vale", None)
SENT = asdict(HIT)


def plant_once(monkeypatch: pytest.MonkeyPatch) -> list[tuple[Any, ...]]:
    plant_source(monkeypatch)
    monkeypatch.setattr(run, "downloads", None)
    monkeypatch.setattr(run, "album_lookups_pending", set[tuple[str, str]]())
    monkeypatch.setattr(run, "album_lookups_waiting", deque[Any]())
    calls: list[tuple[Any, ...]] = []

    def once(*call: Any) -> None:
        calls.append(call)

    monkeypatch.setattr(children, "once", once)
    return calls


def plant_child_that_cannot_start(monkeypatch: pytest.MonkeyPatch) -> None:
    plant_source(monkeypatch)

    def once(*_call: Any) -> None:
        raise OSError(NOT_STARTED)

    monkeypatch.setattr(children, "once", once)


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
    assert events == []
    [(name, request, timeout, _, done)] = onced
    sent = {
        "op": "similar",
        "target": "abcdefghijk",
        "count": 50,
        "shortest": 60.0,
        "longest": 600.0,
    }
    assert (name, request, timeout) == ("planted", sent, 30.0)
    done([{"hit": SENT, "kind": "song"}])
    assert events == [SimilarFound(effect, (Similar(HIT, "song"),))]


def test_an_album_track_out_is_not_asked_again_and_comes_with_its_duration_or_none(
    monkeypatch: pytest.MonkeyPatch, capsys: pytest.CaptureFixture[str]
) -> None:
    onced = plant_once(monkeypatch)
    effect, cover = FindAlbumTrack(HIT, "video"), FindAlbumTrack(HIT, None, tag="cover")
    events: list[Event] = []
    for asked in (effect, cover, effect, cover):
        run.find_album_track(asked, events.append)
    assert events == []
    (name, request, timeout, _, done), (*_, art) = onced
    sent = {"op": "album_track", "hit": SENT, "kind": "video"}
    assert (name, request, timeout) == ("planted", sent, 30.0)
    track = AlbumTrack("youtube:bcdefghijkl", "Paper Moons", "Lumen Vale", None, 180)
    done(asdict(track))
    art(asdict(track))
    for asked in (effect, cover):
        run.find_album_track(asked, events.append)
    (*_, none), (*_, kept) = onced[2:]
    none(None)
    kept(None)
    assert events == [
        AlbumTrackFound(effect, track),
        AlbumTrackFound(cover, track),
        AlbumTrackFound(effect, None),
        AlbumTrackFound(cover, None),
    ]
    assert capsys.readouterr().err.splitlines() == [
        "audio: 'Paper Moons': the audio version bcdefghijkl (180 s)",
        "cover: 'Paper Moons': the album one (Lumen Vale - Paper Moons)",
        "audio: 'Paper Moons': only the video",
        "cover: 'Paper Moons': keeping the video one",
    ]


def test_a_failed_lookup_of_an_album_track_writes_its_reason_on_stderr(
    monkeypatch: pytest.MonkeyPatch, capsys: pytest.CaptureFixture[str]
) -> None:
    onced = plant_once(monkeypatch)
    effect, cover = FindAlbumTrack(HIT, "video"), FindAlbumTrack(HIT, None, tag="cover")
    events: list[Event] = []
    run.find_album_track(effect, events.append)
    run.find_album_track(cover, events.append)
    (*_, done), (*_, again) = onced
    done(SourceFailed("Sign in to confirm you're not a bot"))
    again(SourceFailed("no network"))
    assert events == [
        AlbumTrackFailed(effect, "Sign in to confirm you're not a bot"),
        AlbumTrackFailed(cover, "no network"),
    ]
    assert capsys.readouterr().err.splitlines() == [
        "audio: couldn't look up 'Paper Moons': Sign in to confirm you're not a bot",
        "cover: couldn't look up 'Paper Moons': no network",
    ]


def test_an_album_track_lookup_whose_child_cannot_start_fails_with_its_reason(
    monkeypatch: pytest.MonkeyPatch, capsys: pytest.CaptureFixture[str]
) -> None:
    plant_child_that_cannot_start(monkeypatch)
    effect = FindAlbumTrack(HIT, "video")
    events: list[Event] = []
    run.find_album_track(effect, events.append)
    assert events == [AlbumTrackFailed(effect, NOT_STARTED)]
    assert capsys.readouterr().err.splitlines() == [
        "audio: couldn't look up 'Paper Moons': the planted source could not start"
    ]


def test_a_ref_whose_prefix_has_no_source_fails_without_a_child(
    monkeypatch: pytest.MonkeyPatch, capsys: pytest.CaptureFixture[str]
) -> None:
    onced = plant_once(monkeypatch)
    effect = FindSimilar("mock:x", 50, 60.0, 600.0)
    events: list[Event] = []
    run.find_similar(effect, events.append)
    assert events == [SimilarFailed(effect, "no source for mock")]
    assert onced == []
    assert capsys.readouterr().err.splitlines() == [
        "auto: couldn't find similar tracks for 'mock:x': no source for mock"
    ]
