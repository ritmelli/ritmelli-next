from ritmelli.audio import run
from ritmelli.audio.effects import DeckStarted, GainAimed, LoudnessMeasured
from ritmelli.audio.messages import Measured, Started
from ritmelli.audio.run_level_test import NEW
from ritmelli.audio.run_test import B, Recorded
from ritmelli.audio.run_test import detached as detached
from ritmelli.kernel import Event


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
