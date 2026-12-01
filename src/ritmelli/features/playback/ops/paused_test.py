from dataclasses import replace

import pytest

from ritmelli.audio.effects import LoadDeck, PauseDeck, SilenceQuickSounds
from ritmelli.features.playback.ops.paused import paused
from ritmelli.features.playback.ops.play_stream import play_stream
from ritmelli.features.playback.state import Anchor, PlaybackState, QuickSound, Track
from ritmelli.kernel import State
from ritmelli.sources.effects import Resolve, Resolved

ONE = Track("mock:one", "One")
ON_TOP = (QuickSound("shelf:r2", "Two"),)


def test_a_playing_deck_pauses_and_its_quick_sounds_stop() -> None:
    playing = State().put(PlaybackState(ONE, "playing", on_top=ON_TOP))
    assert paused(playing) == (
        State().put(PlaybackState(ONE, "paused")),
        (PauseDeck(), SilenceQuickSounds()),
    )


def test_a_loading_deck_pauses_with_no_pause_and_loads_from_its_start() -> None:
    start = Anchor(0, 42.0)
    loading = PlaybackState(ONE, "loading", anchor=start, on_top=ON_TOP, starting=True)
    state, effects = paused(State().put(loading))
    held = PlaybackState(ONE, "paused", anchor=start, starting=True)
    assert (state[PlaybackState], effects) == (held, (SilenceQuickSounds(),))
    resolved = Resolved(Resolve("mock:one", lane="deck.load"), "memory:mock:one")
    load_deck = LoadDeck("memory:mock:one", 42.0, False, None, lane="deck.load")
    assert play_stream(state, resolved) == (state, load_deck)


@pytest.mark.parametrize(
    "deck",
    [
        PlaybackState(on_top=ON_TOP),
        PlaybackState(ONE, "paused", on_top=ON_TOP),
        PlaybackState(ONE, "ended", on_top=ON_TOP),
    ],
)
def test_with_nothing_playing_only_the_quick_sounds_stop(deck: PlaybackState) -> None:
    assert paused(State().put(deck)) == (
        State().put(replace(deck, on_top=())),
        (SilenceQuickSounds(),),
    )
