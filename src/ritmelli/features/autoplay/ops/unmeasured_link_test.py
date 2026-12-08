from dataclasses import replace

import pytest

from ritmelli.features.autoplay.on_waited import waited
from ritmelli.features.autoplay.ops.ask_tempo import ask_tempo
from ritmelli.features.autoplay.ops.measured import measured
from ritmelli.features.autoplay.ops.unmeasured import unmeasured
from ritmelli.features.autoplay.state import AutoplayState, VideoTempo
from ritmelli.features.library.state import Tempo
from ritmelli.features.playback.state import PlaybackState, Track
from ritmelli.features.queue.ops.take import take
from ritmelli.features.queue.ops.went_back import went_back
from ritmelli.features.queue.state import Entry, QueueState
from ritmelli.kernel import State
from ritmelli.ports.clock.effects import Wait, Waited
from ritmelli.sources.effects import Resolve

LINK = "youtube:https://www.youtube.com/live/abcdefghijk?si=deck"
VIDEO = "youtube:abcdefghijk"
OTHER = Track("youtube:aaaaaaaaaaa", "Prev", 200.0, tempo=Tempo(118.0, 120.0))
OTHER_DONE = VideoTempo(OTHER.ref, OTHER.tempo)
LIVE_TRACK = Track(LINK, "Live", 180.0, video="abcdefghijk")
LIVE_ENTRY = Entry("q1", LINK, "Live", 180.0, video="abcdefghijk")
RESOLVE = Resolve(VIDEO, lane="autoplay.tempo")
TEN_MINUTES = Waited(
    Wait(600.0, lane=f"autoplay.failed:{VIDEO}"), "2026-01-01T00:10:00+00:00"
)


def test_a_pasted_live_link_with_its_video_is_measured_by_that_video() -> None:
    assert unmeasured(State().put(QueueState(items=(LIVE_ENTRY,)))) == {VIDEO: 180.0}
    assert unmeasured(State().put(PlaybackState(LIVE_TRACK, "playing"))) == {
        VIDEO: 180.0
    }


@pytest.mark.parametrize("video", [None, LINK.removeprefix("youtube:")])
def test_a_pasted_link_with_no_video_yet_is_measured_only_on_the_deck(
    video: str | None,
) -> None:
    deck = PlaybackState(replace(LIVE_TRACK, video=video), "playing")
    entry = replace(LIVE_ENTRY, video=video)
    assert unmeasured(State().put(deck)) == {LINK: 180.0}
    assert unmeasured(State().put(QueueState(items=(entry,)))) == {}


def test_a_live_link_that_failed_on_the_deck_waits_after_previous_puts_it_back() -> (
    None
):
    start = (
        State()
        .put(PlaybackState(LIVE_TRACK, "playing"))
        .put(QueueState(history=(OTHER,)))
        .put(AutoplayState(analyzed=(OTHER_DONE,), settled=True))
    )
    asked = ask_tempo(start)
    assert asked.effects == (RESOLVE,)
    failed = measured(asked.state, VIDEO)
    back = went_back(failed.state, False)
    ready = back.state.put(replace(back.state[PlaybackState], starting=False))
    assert unmeasured(ready) == {}
    assert ask_tempo(ready).effects == ()
    assert waited(ready, TEN_MINUTES).effects == (RESOLVE,)


def test_a_live_link_that_failed_in_the_queue_waits_when_it_reaches_the_deck() -> None:
    start = (
        State()
        .put(PlaybackState(OTHER, "playing"))
        .put(QueueState(items=(LIVE_ENTRY,)))
        .put(AutoplayState(analyzed=(OTHER_DONE,), settled=True))
    )
    asked = ask_tempo(start)
    assert asked.effects == (RESOLVE,)
    failed = measured(asked.state, VIDEO)
    taken = take(failed.state, LIVE_ENTRY.qid)
    assert taken is not None
    on_deck = taken[0].put(PlaybackState(taken[1], "playing"))
    assert unmeasured(on_deck) == {}
    assert ask_tempo(on_deck).effects == ()
    assert waited(on_deck, TEN_MINUTES).effects == (RESOLVE,)
