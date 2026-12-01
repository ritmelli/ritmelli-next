from ritmelli.audio.effects import LoadDeck
from ritmelli.features.queue.on_audio_found import audio_found
from ritmelli.kernel import Outcome, State
from ritmelli.storage.effects import AudioFound, FindAudio


def test_the_file_of_the_record_is_the_reply_that_loads_the_deck() -> None:
    event = AudioFound(FindAudio("r1"), "memory:shelf:r1")
    load_deck = LoadDeck("memory:shelf:r1", 0.0, False, None, lane="deck.load")
    assert audio_found(State(), event) == Outcome(State(), reply_on=load_deck)
