from ritmelli.audio.effects import LoadDeck
from ritmelli.features.playback.state import Anchor, PlaybackState, Track
from ritmelli.features.queue.on_audio_found import audio_found
from ritmelli.kernel import Outcome, State
from ritmelli.storage.effects import AudioFound, FindAudio


def test_the_file_of_the_record_loads_the_deck_from_its_anchor_in_its_lane() -> None:
    one, start = Track("shelf:r1", "One"), Anchor(0, 30.0)
    state = State().put(PlaybackState(one, "loading", repeat=True, anchor=start))
    event = AudioFound(FindAudio("r1", lane="deck.load"), "memory:shelf:r1")
    load_deck = LoadDeck("memory:shelf:r1", 30.0, True, None, lane="deck.load")
    assert audio_found(state, event) == Outcome(state, reply_on=load_deck)
