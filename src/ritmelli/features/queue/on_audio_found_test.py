from ritmelli.audio.effects import LoadDeck
from ritmelli.features.playback.state import PlaybackState, Track
from ritmelli.features.queue.on_audio_found import audio_found
from ritmelli.kernel import Outcome, State
from ritmelli.storage.effects import AudioFound, FindAudio


def test_the_file_of_the_record_loads_the_deck_in_the_same_lane() -> None:
    state = State().put(PlaybackState(Track("shelf:r1", "One"), "loading"))
    event = AudioFound(FindAudio("r1", lane="deck.load"), "memory:shelf:r1")
    load_deck = LoadDeck("memory:shelf:r1", 0.0, False, None, lane="deck.load")
    assert audio_found(state, event) == Outcome(state, reply_on=load_deck)
