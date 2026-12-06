from ritmelli.audio import run
from ritmelli.audio.effects import (
    DeckStarted,
    GainAimed,
    LoadDeck,
    LoudnessMeasured,
    PrepareTransition,
    SwapStream,
)
from ritmelli.audio.feeder import Feed
from ritmelli.audio.messages import Measured, Started
from ritmelli.audio.run_level_test import NEW
from ritmelli.audio.run_test import B, Recorded, attached
from ritmelli.audio.run_test import detached as detached
from ritmelli.kernel import Event

STREAM = LoadDeck("https://a", 0.0, False, None)
NEXT = LoadDeck("b.wav", 0.0, False, -12.0)


def test_a_load_amid_the_measure_of_the_track_before_does_not_aim_the_new_one() -> None:
    posted: list[Event] = []

    def post(event: Event) -> None:
        posted.append(event)
        if isinstance(event, LoudnessMeasured):
            run.load_deck(B, posted.append)

    run.attach(Recorded(), post, lambda _stream, _done: lambda: None)
    run.load_deck(NEW, posted.append)
    run.on_event(Started(1, 0, 0.0))
    run.on_event(Measured(1, -30.0, True))
    run.on_event(Started(2, 0, 0.0))
    assert posted == [
        DeckStarted(NEW, 0, 0.0),
        LoudnessMeasured(NEW, -30.0),
        GainAimed(NEW, 9.0),
        DeckStarted(B, 0, 0.0),
    ]


def test_a_stream_measured_whole_is_swapped_with_no_measure_and_planned_at_it() -> None:
    sound, posted = attached()
    run.load_deck(STREAM, posted.append)
    run.on_event(Measured(1, -14.0, True))
    run.swap_stream(SwapStream("a.webm", None), posted.append)
    run.prepare_transition(PrepareTransition(NEXT), posted.append)
    planned = (Feed(2, "b.wav", 0.0, False, False), (-14.0, -12.0))
    assert (sound.asked, sound.calls[-1]) == ([], planned)
