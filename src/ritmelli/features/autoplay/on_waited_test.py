import pytest

from ritmelli.features.autoplay.on_waited import waited
from ritmelli.features.autoplay.state import AutoplayState, VideoTempo
from ritmelli.features.library.state import LibraryState
from ritmelli.features.playback.state import PlaybackState, Track
from ritmelli.features.queue.state import Entry, QueueState
from ritmelli.features.transition.state import TransitionState
from ritmelli.kernel import Outcome, State
from ritmelli.ports.clock.effects import Wait, Waited
from ritmelli.sources.effects import Resolve

VIDEO = "youtube:deck0000001"
DECK = PlaybackState(Track(VIDEO, "Deck", 240.0), "playing")
SIMILAR = Entry("q1", "youtube:similar0001", "Similar", 180.0, similar=True)
START = State().put(DECK).put(QueueState(items=(SIMILAR,))).put(AutoplayState())
TICK = Waited(Wait(30.0, lane="autoplay.tempo"), "2026-01-01T00:00:00+00:00")
MEASURED = AutoplayState(
    analyzed=(VideoTempo(VIDEO, None), VideoTempo(SIMILAR.ref, None))
)


def test_the_wait_asks_for_the_stream_of_the_first_video_with_no_tempo() -> None:
    asked = START.put(AutoplayState(analyzing=VIDEO))
    resolve = Resolve(VIDEO, lane="autoplay.tempo")
    assert waited(START, TICK) == Outcome(asked, effects=(resolve,))


@pytest.mark.parametrize(
    "start",
    [
        START.put(AutoplayState(on=False)),
        START.put(PlaybackState(DECK.track, "paused")),
        START.put(MEASURED),
    ],
)
def test_nothing_is_asked_with_autoplay_off_the_deck_paused_or_all_measured(
    start: State,
) -> None:
    assert waited(start, TICK) == Outcome(start)


@pytest.mark.parametrize(
    "busy", [LibraryState(analyzing="r1"), TransitionState(stage="planning")]
)
def test_while_the_library_measures_or_the_transition_is_planned_it_looks_again(
    busy: LibraryState | TransitionState,
) -> None:
    start = START.put(busy)
    again = Wait(1.0, lane="autoplay.tempo")
    assert waited(start, TICK) == Outcome(start, effects=(again,))
