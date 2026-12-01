from ritmelli.audio import run
from ritmelli.audio.effects import (
    DeckEnded,
    DeckMoved,
    DeckPaused,
    DeckResumed,
    PauseDeck,
    PositionRead,
    ReadPosition,
    RepeatDeck,
    ResumeDeck,
    SeekDeck,
    StopDeck,
)
from ritmelli.audio.feeder import Feed
from ritmelli.audio.messages import (
    Continue,
    Continued,
    Ended,
    Held,
    Hold,
    Jump,
    Moved,
    Unload,
)
from ritmelli.audio.run_test import NOW, A, B, attached
from ritmelli.audio.run_test import detached as detached
from ritmelli.kernel import Event


def ofs(events: list[Event]) -> list[int]:
    return [id(vars(event)["of"]) for event in events]


def test_pause_resume_and_seek_take_a_token_each_and_post_the_answer_of_it() -> None:
    sound, posted = attached()
    pause, resume, seek = PauseDeck(), ResumeDeck(), SeekDeck(30.0)
    run.load_deck(A, posted.append)
    run.pause_deck(pause, posted.append)
    run.resume_deck(resume, posted.append)
    run.seek_deck(seek, posted.append)
    run.on_event(Moved(token=4, frame=1440, seconds=30.0))
    run.on_event(Continued(token=3, frame=960, seconds=1.5))
    run.on_event(Held(token=2, frame=480, seconds=1.5))
    assert sound.calls[3:] == [
        Hold(token=2, deck=0),
        Continue(token=3, deck=0),
        Feed(generation=2, stream="a.webm", seconds=30.0, measure=False, repeat=True),
        Jump(token=4, deck=0, generation=2, seconds=30.0),
    ]
    assert posted == [
        DeckMoved(seek, 1440, 30.0),
        DeckResumed(resume, 960, 1.5),
        DeckPaused(pause, 480, 1.5),
    ]
    assert ofs(posted) == [id(seek), id(resume), id(pause)]


def test_repeat_deck_reaches_the_sound_and_the_next_seek_from_each_state() -> None:
    sound, posted = attached()
    run.repeat_deck(RepeatDeck(True), posted.append)
    run.load_deck(B, posted.append)
    for on in (False, True, True, False):
        run.repeat_deck(RepeatDeck(on), posted.append)
        run.seek_deck(SeekDeck(2.0), posted.append)
    said = [call for call in sound.calls if isinstance(call, str)]
    fed = [
        (call.seconds, call.repeat) for call in sound.calls if isinstance(call, Feed)
    ]
    assert said == [
        "repeat True",
        "repeat False",
        "repeat True",
        "repeat True",
        "repeat False",
    ]
    assert fed == [(0.0, False), (2.0, False), (2.0, True), (2.0, True), (2.0, False)]
    assert posted == []


def test_read_position_says_the_second_of_the_meter_only_with_a_track_on() -> None:
    sound, posted = attached()
    first, second, third, last = map(ReadPosition, ("a", "save:a", "b", "c"))
    run.read_position(first, posted.append)
    run.load_deck(B, posted.append)
    run.read_position(second, posted.append)
    sound.now = None
    run.read_position(third, posted.append)
    sound.now = NOW
    run.stop_deck(StopDeck(), posted.append)
    run.read_position(last, posted.append)
    assert posted == [
        PositionRead(first, 0.0),
        PositionRead(second, 1.5),
        PositionRead(third, 0.0),
        PositionRead(last, 0.0),
    ]
    assert ofs(posted) == [id(first), id(second), id(third), id(last)]
    assert sound.calls[3:] == ["halt", Unload(token=2, deck=0)]


def test_each_end_of_the_load_posts_deck_ended_until_another_load_comes() -> None:
    _, posted = attached()
    run.load_deck(A, posted.append)
    run.seek_deck(SeekDeck(30.0), posted.append)
    run.on_event(Ended(token=1, frame=960, seconds=31.0))
    run.on_event(Ended(token=1, frame=1440, seconds=31.0))
    run.load_deck(B, posted.append)
    run.on_event(Ended(token=1, frame=1920, seconds=31.0))
    assert posted == [DeckEnded(A, 960, 31.0), DeckEnded(A, 1440, 31.0)]
    assert ofs(posted) == [id(A), id(A)]
