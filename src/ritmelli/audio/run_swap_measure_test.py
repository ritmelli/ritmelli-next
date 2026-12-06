from ritmelli.audio import run
from ritmelli.audio.effects import (
    DeckStarted,
    GainAimed,
    LoadDeck,
    LoudnessMeasured,
    SwapStream,
)
from ritmelli.audio.messages import Measured, Started
from ritmelli.audio.run_test import attached
from ritmelli.audio.run_test import detached as detached

STREAM = LoadDeck("https://a", 0.0, False, None, "youtube:a")


def test_the_measure_of_a_file_after_the_whole_one_of_its_stream_is_posted() -> None:
    sound, posted = attached()
    run.load_deck(STREAM, posted.append)
    run.on_event(Started(1, 0, 0.0))
    run.swap_stream(SwapStream("a.webm", None), posted.append)
    run.on_event(Measured(1, -14.0, True))
    sound.asked[0][1](-9.0)
    assert posted == [
        DeckStarted(STREAM, 0, 0.0),
        LoudnessMeasured(STREAM, -14.0),
        GainAimed(STREAM, 3.0),
        LoudnessMeasured(STREAM, -9.0),
        GainAimed(STREAM, -2.0),
    ]
