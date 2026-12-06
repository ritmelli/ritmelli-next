from ritmelli.audio import run
from ritmelli.audio.effects import LoadDeck, PrepareTransition, SeekDeck, SwapStream
from ritmelli.audio.feeder import Feed
from ritmelli.audio.messages import Measured
from ritmelli.audio.run_test import attached
from ritmelli.audio.run_test import detached as detached

STREAM = LoadDeck("https://a", 0.0, False, None)
NEXT = LoadDeck("b.wav", 0.0, False, -12.0)


def test_a_stream_measured_whole_is_swapped_with_no_measure_and_planned_at_it() -> None:
    sound, posted = attached()
    run.load_deck(STREAM, posted.append)
    run.on_event(Measured(1, -14.0, True))
    run.swap_stream(SwapStream("a.webm", None), posted.append)
    run.seek_deck(SeekDeck(30.0), posted.append)
    run.prepare_transition(PrepareTransition(NEXT), posted.append)
    planned = (Feed(3, "b.wav", 0.0, False, False), (-14.0, -12.0))
    assert (sound.asked, sound.calls[-1]) == ([], planned)


def test_a_stream_measured_in_part_has_its_file_measured_at_the_swap() -> None:
    sound, posted = attached()
    run.load_deck(STREAM, posted.append)
    run.seek_deck(SeekDeck(30.0), posted.append)
    run.on_event(Measured(1, -14.0, False))
    run.swap_stream(SwapStream("a.webm", None), posted.append)
    assert [stream for stream, _ in sound.asked] == ["a.webm"]
