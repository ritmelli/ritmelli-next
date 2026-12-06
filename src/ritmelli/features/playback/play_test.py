from dataclasses import replace

from ritmelli.features.library.state import LibraryState, Record, Tempo
from ritmelli.features.playback.play import Play, Played
from ritmelli.features.playback.state import PlaybackState, Track
from ritmelli.features.queue.state import DeckAsked
from ritmelli.kernel import Outcome, Rejected, State
from ritmelli.testing import run

R1 = Record("r1", "One", 200.0, None, "cover", "Channel", "", last_position=42.0)
DECK = Played(on_top=False)
BPM = Tempo(98.0, None)


def test_a_record_the_shelf_lacks_is_refused() -> None:
    start = State().put(LibraryState(shelf=(R1,)))
    refused = Rejected("playback.missing")
    assert run(start, Play("x")) == Outcome(start, rejected=refused)


def test_resume_plays_from_the_last_position_and_the_same_record_keeps_repeat() -> None:
    deck = PlaybackState(Track("shelf:r1", "One"), repeat=True)
    start = State().put(LibraryState(shelf=(R1,))).put(deck)
    asked = DeckAsked(Track("shelf:r1", "One", 200.0, "Channel", "cover"), 42.0, True)
    played = run(start, Play("r1", resume=True))
    assert played == Outcome(start, events=(asked,), result=DECK)


def test_a_record_of_no_length_plays_from_0_with_its_video_and_repeat_asked() -> None:
    record = replace(R1, duration=None, youtube_id="abcdefghijk", tempo=BPM)
    start = State().put(LibraryState(shelf=(record,)))
    track = Track("shelf:r1", "One", None, "Channel", "cover", BPM, "abcdefghijk")
    asked = DeckAsked(track, 0.0, True)
    played = run(start, Play("r1", repeat=True))
    assert played == Outcome(start, events=(asked,), result=DECK)
