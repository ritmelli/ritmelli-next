import re
import time
from dataclasses import replace
from pathlib import Path
from typing import Any

import pytest

from ritmelli.kernel import Event
from ritmelli.sources import children, run
from ritmelli.sources.children import SourceFailed
from ritmelli.sources.effects import (
    AlbumTrackFailed,
    AlbumTrackFound,
    ChannelFound,
    DownloadAudio,
    Downloaded,
    DownloadFailed,
    DownloadProgressed,
    FindAlbumTrack,
    FindChannel,
)
from ritmelli.sources.run_find_test import (
    HIT,
    SENT,
    plant_child_that_cannot_start,
    plant_once,
)
from ritmelli.sources.run_test import NOT_STARTED, plant_ask, plant_source


def test_a_download_sends_progress_then_its_file_and_when_it_came(
    monkeypatch: pytest.MonkeyPatch, tmp_path: Path
) -> None:
    onced = plant_once(monkeypatch)
    run.download_into(tmp_path)
    effect = DownloadAudio("j1", "planted:abcdefghijk")
    events: list[Event] = []
    run.download_audio(effect, events.append)
    assert events == []
    [(name, request, timeout, progress, done)] = onced
    sent = {"op": "download", "target": "abcdefghijk", "folder": str(tmp_path)}
    assert (name, request, timeout) == ("planted", sent, None)
    progress(0.5)
    before = time.strftime("%Y-%m-%dT%H:%M:%S")
    done({"file": "abcdefghijk.webm", "hit": SENT})
    added = vars(events[-1])["added"]
    assert re.fullmatch(r"\d{4}-\d\d-\d\dT\d\d:\d\d:\d\d", added)
    assert before <= added <= time.strftime("%Y-%m-%dT%H:%M:%S")
    assert events == [
        DownloadProgressed("j1", 0.5),
        Downloaded(effect, "abcdefghijk.webm", HIT, added),
    ]


def test_a_download_with_no_folder_fails_without_a_child(
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    onced = plant_once(monkeypatch)
    effect = DownloadAudio("j1", "planted:abcdefghijk")
    events: list[Event] = []
    run.download_audio(effect, events.append)
    assert events == [DownloadFailed(effect, "no download folder")]
    assert onced == []


def test_a_download_whose_child_cannot_start_fails_with_its_reason(
    monkeypatch: pytest.MonkeyPatch, tmp_path: Path
) -> None:
    plant_child_that_cannot_start(monkeypatch)
    monkeypatch.setattr(run, "downloads", tmp_path)
    effect = DownloadAudio("j1", "planted:abcdefghijk")
    events: list[Event] = []
    run.download_audio(effect, events.append)
    assert events == [DownloadFailed(effect, NOT_STARTED)]


class WatchedLock:
    def __init__(self) -> None:
        self.left = self.now()

    @staticmethod
    def now() -> tuple[frozenset[tuple[str, str]], tuple[Any, ...]]:
        return frozenset(run.album_lookups_pending), tuple(run.album_lookups_waiting)

    def __enter__(self) -> None:
        assert self.now() == self.left

    def __exit__(self, *_: object) -> None:
        self.left = self.now()


def test_five_album_lookups_run_at_once_and_each_end_starts_the_next_waiting(
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    onced = plant_once(monkeypatch)
    monkeypatch.setattr(run, "album_lookups_lock", WatchedLock())
    hits = [replace(HIT, ref=f"planted:{letter * 11}") for letter in "abcdefg"]
    asked = [FindAlbumTrack(each, "video") for each in hits]
    events: list[Event] = []
    for effect in (*asked, asked[6]):
        run.find_album_track(effect, events.append)

    def started() -> list[str]:
        return [request["hit"]["ref"] for _, request, *_ in onced]

    assert started() == [each.ref for each in hits[:5]]
    onced[0][-1](None)
    onced[1][-1](SourceFailed("no network"))
    assert started() == [each.ref for each in hits]
    for *_, done in onced[2:]:
        done(None)
    assert events == [
        AlbumTrackFound(asked[0], None),
        AlbumTrackFailed(asked[1], "no network"),
        *(AlbumTrackFound(each, None) for each in asked[2:]),
    ]


def test_a_channel_asked_during_a_lookup_waits_on_its_thread_and_a_failure_is_logged(
    monkeypatch: pytest.MonkeyPatch, capsys: pytest.CaptureFixture[str]
) -> None:
    plant_source(monkeypatch)
    videos = ("abcdefghijk", "bcdefghijkl", "cdefghijklm")
    first, during, later = (FindChannel(f"planted:{video}") for video in videos)
    events, handed = list[Event](), list[FindChannel]()
    gone = ChildProcessError("the planted source quit")
    asked = plant_ask(monkeypatch, gone, "Tide Band", "Lumen Vale")
    planted = children.ask

    def asking(*request: Any) -> Any:
        if not handed:
            handed.append(during)
            run.find_channel(during, events.append)
        return planted(*request)

    monkeypatch.setattr(children, "ask", asking)
    run.find_channel(first, events.append)
    run.find_channel(later, events.append)
    assert events == [
        ChannelFound(during, "Tide Band"),
        ChannelFound(later, "Lumen Vale"),
    ]
    assert asked == [("planted", {"op": "channel", "target": v}, 10.0) for v in videos]
    assert capsys.readouterr().err == (
        "channel: couldn't look up planted:abcdefghijk: the planted source quit\n"
    )
