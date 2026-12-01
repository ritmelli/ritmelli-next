from ritmelli.features.playback.state import PlaybackState, Track
from ritmelli.features.queue.on_audio_missing import audio_missing
from ritmelli.kernel import Message, Outcome, Rejected, State
from ritmelli.storage.effects import AudioMissing, FindAudio


def test_a_record_with_no_audio_file_leaves_the_deck_and_the_deck_says_why() -> None:
    deck = State().put(PlaybackState(Track("shelf:mock:missing", "Gone"), "loading"))
    event = AudioMissing(FindAudio("mock:missing", lane="deck.load"))
    why = {"title": "Gone", "detail": "no audio file"}
    text = 'Couldn\'t play "Gone" (no audio file).'
    assert audio_missing(deck, event) == Outcome(
        State().put(PlaybackState(error=Message("queue.play_failed", why, text))),
        rejected=Rejected("queue.play_failed", **why),
    )
