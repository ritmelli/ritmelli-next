from dataclasses import replace

import pytest

from ritmelli.audio.effects import PositionRead, ReadPosition, SeekDeck
from ritmelli.features.playback.state import Anchor, PlaybackState, Track
from ritmelli.features.queue.on_position_read import position_read
from ritmelli.features.queue.ops.went_back import WentBack
from ritmelli.features.queue.state import Entry, QueueState
from ritmelli.kernel import Outcome, Rejected, State
from ritmelli.sources.effects import Resolve

ZERO = Track("mock:zero", "Zero")
ONE = Track("mock:one", "One")
TWO = Track("mock:two", "Two", 200.0, "Channel", "mock:cover")
READ = ReadPosition("mock:two")
HISTORY = QueueState(history=(ZERO, ONE))


def test_past_3_s_or_with_no_history_the_record_starts_over_and_ended_plays() -> None:
    playing = State().put(HISTORY).put(PlaybackState(TWO, "playing"))
    assert position_read(playing, PositionRead(READ, 3.5)) == Outcome(
        playing, effects=(SeekDeck(0.0),), result=WentBack("start")
    )
    ended = State().put(PlaybackState(TWO, "ended"))
    assert position_read(ended, PositionRead(READ, 1.0)) == Outcome(
        State().put(PlaybackState(TWO, "playing")),
        effects=(SeekDeck(0.0),),
        result=WentBack("start"),
    )


def test_up_to_3_s_the_record_goes_first_in_the_queue_and_the_last_one_loads() -> None:
    three = Entry("q1", "mock:three", "Three")
    queue = replace(HISTORY, items=(three,), next_qid=2)
    playing = PlaybackState(TWO, "playing", anchor=Anchor(9, 3.0))
    two = Entry("q2", "mock:two", "Two", 200.0, "Channel", "mock:cover")
    left = QueueState(items=(two, three), history=(ZERO,), next_qid=3)
    deck = PlaybackState(ONE, "loading", anchor=Anchor(0, 0.0), starting=True)
    resolve = Resolve("mock:one", lane="deck.load")
    assert position_read(
        State().put(queue).put(playing), PositionRead(READ, 3.0)
    ) == Outcome(
        State().put(left).put(deck), effects=(resolve,), result=WentBack("previous")
    )


@pytest.mark.parametrize(
    "deck",
    [
        PlaybackState(),
        PlaybackState(ONE, "playing"),
        PlaybackState(TWO, "loading", anchor=Anchor(0, 0.0), starting=True),
    ],
)
def test_a_deck_that_changed_before_the_second_came_refuses_and_stays(
    deck: PlaybackState,
) -> None:
    start = State().put(HISTORY).put(deck)
    assert position_read(start, PositionRead(READ, 1.0)) == Outcome(
        start, rejected=Rejected("queue.deck_changed")
    )
