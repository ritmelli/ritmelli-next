import json
from dataclasses import replace

from ritmelli.audio.effects import RepeatDeck, SeekDeck
from ritmelli.features.playback.repeat import Repeat
from ritmelli.features.playback.state import Anchor, PlaybackState, Track
from ritmelli.kernel import Outcome, State
from ritmelli.testing import run

ONE = Track("mock:one", "One")
ENDED = PlaybackState(ONE, "ended", anchor=Anchor(9, 180.0))


def test_the_example_turns_repeat_on_and_a_playing_deck_goes_on() -> None:
    playing = PlaybackState(ONE, "playing", anchor=Anchor(9, 12.0))
    example = Repeat(**json.loads(json.dumps(Repeat.EXAMPLE)))
    assert run(playing, example) == Outcome(
        State().put(replace(playing, repeat=True)), effects=(RepeatDeck(True),)
    )


def test_turned_on_at_the_end_the_record_plays_again_from_0() -> None:
    again = replace(ENDED, status="playing", repeat=True)
    assert run(ENDED, Repeat(True)) == Outcome(
        State().put(again), effects=(RepeatDeck(True), SeekDeck(0.0))
    )


def test_turned_off_at_the_end_the_deck_stays_as_it_is() -> None:
    assert run(ENDED, Repeat(False)) == Outcome(
        State().put(ENDED), effects=(RepeatDeck(False),)
    )
