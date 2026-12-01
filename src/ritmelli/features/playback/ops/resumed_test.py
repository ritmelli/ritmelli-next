from ritmelli.audio.effects import DeckPaused, LoadDeck, PauseDeck
from ritmelli.features.playback.on_deck_paused import deck_paused
from ritmelli.features.playback.ops.load import load
from ritmelli.features.playback.ops.paused import paused
from ritmelli.features.playback.ops.play_stream import play_stream
from ritmelli.features.playback.ops.resumed import resumed
from ritmelli.features.playback.state import PlaybackState, Track
from ritmelli.kernel import Outcome, State
from ritmelli.storage.effects import AudioFound, FindAudio

ONE = Track("shelf:r1", "One")


def test_a_deck_paused_while_it_loads_loads_on_and_starts_at_its_second() -> None:
    loading, _ = load(State(), ONE, 30.0, False)
    held, _ = paused(loading)
    late = deck_paused(held, DeckPaused(PauseDeck(), 5, 12.0)).state
    assert resumed(late) == Outcome(loading)
    deck = LoadDeck("memory:shelf:r1", 30.0, False, None, lane="deck.load")
    found = AudioFound(FindAudio("r1", lane="deck.load"), "memory:shelf:r1")
    assert play_stream(loading, found) == Outcome(loading, reply_on=deck)


def test_a_playing_deck_stays_as_it_is() -> None:
    playing = State().put(PlaybackState(ONE, "playing"))
    assert resumed(playing) == Outcome(playing)
