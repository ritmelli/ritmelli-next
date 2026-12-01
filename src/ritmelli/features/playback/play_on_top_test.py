from ritmelli.features.library.state import LibraryState, Record
from ritmelli.features.playback.play import Play, Played
from ritmelli.features.playback.state import PlaybackState, Track
from ritmelli.features.queue.state import DeckAsked
from ritmelli.kernel import Outcome, State
from ritmelli.storage.effects import FindAudio
from ritmelli.testing import run

R1 = Record("r1", "One", 200.0, None, None, None, "")
R2 = Record("r2", "Horn", 15.0, None, None, None, "")
ON_TOP = Played(on_top=True)


def test_a_record_of_15_s_plays_on_top_and_leaves_the_deck_alone() -> None:
    start = State().put(LibraryState(shelf=(R2,)))
    find = FindAudio("r2", lane="quick.find")
    assert run(start, Play("r2")) == Outcome(start, effects=(find,), result=ON_TOP)


def test_a_short_record_with_a_start_or_with_resume_plays_on_the_deck() -> None:
    another = PlaybackState(Track("shelf:r1", "One"), repeat=True)
    start = State().put(LibraryState(shelf=(R2,))).put(another)
    horn, deck = Track("shelf:r2", "Horn", 15.0), Played(on_top=False)
    from_3 = Outcome(start, events=(DeckAsked(horn, 3.0, False),), result=deck)
    from_0 = Outcome(start, events=(DeckAsked(horn, 0.0, False),), result=deck)
    assert run(start, Play("r2", start=3.0)) == from_3
    assert run(start, Play("r2", resume=True)) == from_0


def test_a_long_record_asked_on_top_plays_on_top() -> None:
    start = State().put(LibraryState(shelf=(R1,)))
    find = FindAudio("r1", lane="quick.find")
    on_top = Outcome(start, effects=(find,), result=ON_TOP)
    assert run(start, Play("r1", on_top=True)) == on_top
