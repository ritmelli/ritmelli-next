import queue
import re
import sys
import threading
import time
from pathlib import Path
from types import SimpleNamespace
from typing import Any

import pytest

from ritmelli.kernel import Event
from ritmelli.sources import children, run
from ritmelli.sources.effects import (
    ChannelFound,
    DownloadAudio,
    Downloaded,
    DownloadFailed,
    DownloadProgressed,
    FindChannel,
)
from ritmelli.sources.run_find_test import (
    HIT,
    SENT,
    plant_child_that_cannot_start,
    plant_once,
)
from ritmelli.sources.run_test import NOT_STARTED, plant_source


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


def test_two_channels_are_asked_of_reserves_side_by_side_and_a_failure_is_logged(
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    plant_source(monkeypatch)
    videos = ("abcdefghijk", "bcdefghijkl")
    failed, found = (FindChannel(f"planted:{video}") for video in videos)
    both, asked = threading.Barrier(3, timeout=1.0), dict[str, tuple[Any, ...]]()

    def reserve(*request: Any) -> str:
        asked[request[1]["target"]] = (*request, threading.current_thread().daemon)
        both.wait()
        if request[1]["target"] == videos[0]:
            raise ChildProcessError("the planted source quit")
        return "Tide Band"

    monkeypatch.setattr(children, "ask_reserve", reserve)
    told, events = queue.SimpleQueue[str](), queue.SimpleQueue[Event]()
    monkeypatch.setattr(sys, "stderr", SimpleNamespace(write=told.put))
    run.find_channel(failed, events.put)
    run.find_channel(found, events.put)
    both.wait()
    assert events.get(timeout=1.0) == ChannelFound(found, "Tide Band")
    assert told.get(timeout=1.0) == (
        "channel: couldn't look up planted:abcdefghijk: the planted source quit"
    )
    timeout = run.CHANNEL_TIMEOUT
    sent = {
        v: ("planted", {"op": "channel", "target": v}, timeout, True) for v in videos
    }
    assert asked == sent
