from dataclasses import replace

from ritmelli.audio.effects import LoadDeck
from ritmelli.features.playback.ops.load import load
from ritmelli.features.playback.ops.play_stream import play_stream
from ritmelli.features.playback.ops.resumed import resumed
from ritmelli.features.playback.state import PlaybackState, Track
from ritmelli.kernel import Outcome, State
from ritmelli.sources.effects import Resolved

ONE = Track("shelf:r1", "One")


def test_a_deck_paused_while_it_loads_loads_on_and_starts_at_its_second() -> None:
    asked, resolve = load(State(), ONE, 30.0, False)
    loading = asked.put(replace(asked[PlaybackState], starting=True))
    held = loading.put(replace(loading[PlaybackState], status="paused"))
    assert resumed(held) == Outcome(loading)
    deck = LoadDeck("memory:shelf:r1", 30.0, False, None, lane="deck.load")
    assert play_stream(loading, Resolved(resolve, "memory:shelf:r1")) == (loading, deck)


def test_a_playing_deck_stays_as_it_is() -> None:
    playing = State().put(PlaybackState(ONE, "playing"))
    assert resumed(playing) == Outcome(playing)
