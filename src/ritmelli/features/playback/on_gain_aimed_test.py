from dataclasses import replace

from ritmelli.audio.effects import GainAimed, LoadDeck
from ritmelli.features.playback.on_gain_aimed import gain_aimed
from ritmelli.features.playback.state import PlaybackState, Track
from ritmelli.kernel import Outcome, State


def test_the_deck_keeps_the_gain_to_a_tenth_of_a_decibel() -> None:
    deck = PlaybackState(Track("shelf:r1", "One"), "playing", gain_db=9.0)
    aimed = GainAimed(LoadDeck("memory:shelf:r1", 0.0, False, None), -5.54)
    assert gain_aimed(State().put(deck), aimed) == Outcome(
        State().put(replace(deck, gain_db=-5.5))
    )
