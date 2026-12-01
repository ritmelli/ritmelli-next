from ritmelli.features.library.state import LibraryState, Record
from ritmelli.features.playback.state import Anchor, PlaybackState, Track
from ritmelli.features.queue.on_deck_asked import deck_asked
from ritmelli.features.queue.state import DeckAsked, QueueState
from ritmelli.kernel import Outcome, State
from ritmelli.storage.effects import FindAudio

FIND = FindAudio("r1", lane="deck.load")


def test_the_asked_second_and_repeat_go_on_to_the_load_of_the_deck() -> None:
    one = Track("shelf:r1", "One")
    asked = deck_asked(State(), DeckAsked(one, 30.0, True))
    loading = PlaybackState(
        one, "loading", repeat=True, anchor=Anchor(0, 30.0), starting=True
    )
    assert asked == Outcome(State().put(loading), effects=(FIND,))


def test_the_track_on_the_deck_goes_to_the_history_and_the_start_is_cut() -> None:
    zero, one = Track("mock:zero", "Zero"), Track("shelf:r1", "One", 200.0)
    playing = State().put(PlaybackState(zero, "playing", anchor=Anchor(9, 12.0)))
    deck = PlaybackState(one, "loading", anchor=Anchor(0, 199.95), starting=True)
    after = State().put(QueueState(history=(zero,))).put(deck)
    asked = DeckAsked(one, 500.0, False)
    assert deck_asked(playing, asked) == Outcome(after, effects=(FIND,))


def test_the_video_on_the_deck_asked_as_its_record_stays_out_of_the_history() -> None:
    record = Record("r1", "One", None, "aaaaaaaaaaa", None, None, "")
    video = PlaybackState(Track("youtube:aaaaaaaaaaa", "One"), "loading")
    start = State().put(LibraryState(shelf=(record,))).put(video)
    one = Track("shelf:r1", "One")
    deck = PlaybackState(one, "loading", anchor=Anchor(0, 5.0), starting=True)
    asked = deck_asked(start, DeckAsked(one, 5.0, False))
    assert asked == Outcome(start.put(deck), effects=(FIND,))
