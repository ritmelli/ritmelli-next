import json
from dataclasses import replace

from ritmelli.audio.effects import RepeatDeck, SeekDeck
from ritmelli.features.playback.repeat import Repeat
from ritmelli.features.playback.state import PlaybackState
from ritmelli.features.transition.state import DeckChanged
from ritmelli.kernel import Outcome, State
from ritmelli.testing import run

ENDED = PlaybackState(status="ended")
KEPT = (DeckChanged(moved=False),)


def test_the_example_turns_repeat_on_and_an_idle_deck_stays_idle() -> None:
    example = Repeat(**json.loads(json.dumps(Repeat.EXAMPLE)))
    assert run(PlaybackState(), example) == Outcome(
        State().put(PlaybackState(repeat=True)),
        effects=(RepeatDeck(True),),
        events=KEPT,
    )


def test_turned_on_at_the_end_the_record_plays_again_from_0() -> None:
    again = replace(ENDED, status="playing", repeat=True)
    assert run(ENDED, Repeat(True)) == Outcome(
        State().put(again), effects=(RepeatDeck(True), SeekDeck(0.0))
    )


def test_turned_off_at_the_end_the_deck_stays_as_it_is() -> None:
    assert run(ENDED, Repeat(False)) == Outcome(
        State().put(ENDED), effects=(RepeatDeck(False),), events=KEPT
    )
