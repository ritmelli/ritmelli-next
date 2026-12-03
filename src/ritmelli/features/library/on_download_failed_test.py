from dataclasses import replace

import pytest

from ritmelli.audio.effects import StopDeck
from ritmelli.features.library.on_download_failed import download_failed
from ritmelli.features.library.state import Download, LibraryState
from ritmelli.features.playback.ops.resumed import resumed
from ritmelli.features.playback.state import Anchor, PlaybackState, Track
from ritmelli.features.queue.state import DeckAsked, Entry, QueueState
from ritmelli.kernel import Outcome, State, message
from ritmelli.sources.effects import DownloadAudio, DownloadFailed, Resolve

TWO = "youtube:bbbbbbbbbbb"
RUNNING = Download(TWO, "download", "Two", "running", 0.5, None, None, True, 0.0)
FAILED = DownloadFailed(DownloadAudio(TWO, TWO), "gone")
SAID = message(download_failed.__module__, "download.failed", detail="gone")
THREE = replace(RUNNING, id="youtube:ccccccccccc")
START = State().put(LibraryState(downloads=(RUNNING, THREE)))
ERROR = replace(RUNNING, status="error", error=SAID)
AFTER = State().put(LibraryState(downloads=(ERROR, THREE)))
OTHERS = (
    PlaybackState(Track("youtube:ccccccccccc", "Three"), "loading"),
    PlaybackState(Track(TWO, "Two"), "playing"),
)
DROPPED = Track(TWO, "Two", 300.0)
WAITING = message("ritmelli.features.queue", "queue.stream_refused", detail="403")
LOADING = PlaybackState(
    DROPPED, "loading", WAITING, anchor=Anchor(0, 200.0), starting=True
)
RETRYING = QueueState(retrying=TWO, retries=1)


@pytest.mark.parametrize(
    ("queue", "left"),
    (
        (QueueState(), QueueState()),
        (RETRYING, QueueState(history=(Track(TWO, "Two"),), played=(TWO,))),
    ),
)
def test_the_deck_loading_the_video_stops_and_a_retried_track_goes_to_history(
    queue: QueueState, left: QueueState
) -> None:
    start = START.put(queue).put(PlaybackState(Track(TWO, "Two"), "loading"))
    why = {"title": "Two", "detail": "gone"}
    error = message("ritmelli.features.queue", "queue.play_failed", **why)
    assert download_failed(start, FAILED) == Outcome(
        AFTER.put(left).put(PlaybackState(error=error)),
        effects=(StopDeck(lane="deck.load"),),
    )


@pytest.mark.parametrize("deck", OTHERS)
def test_a_deck_off_the_loading_of_the_video_stays(deck: PlaybackState) -> None:
    assert download_failed(START.put(deck), FAILED) == Outcome(AFTER.put(deck))


def test_the_queue_goes_on_when_the_download_of_a_retried_track_fails() -> None:
    start = START.put(replace(RETRYING, items=(Entry("q1", "mock:one", "One"),)))
    one = PlaybackState(
        Track("mock:one", "One"), "loading", anchor=Anchor(0, 0.0), starting=True
    )
    left = QueueState(history=(DROPPED,), played=(TWO,))
    stop, resolve = StopDeck(lane="deck.load"), Resolve("mock:one", lane="deck.load")
    assert download_failed(start.put(LOADING), FAILED) == Outcome(
        AFTER.put(left).put(one), effects=(stop, resolve)
    )


def test_resume_then_plays_the_retried_track_not_the_one_before() -> None:
    before = Track("mock:one", "One")
    start = START.put(replace(RETRYING, history=(before,))).put(LOADING)
    stopped = download_failed(start, FAILED).state
    assert resumed(stopped).events == (DeckAsked(DROPPED, 0.0, False),)
