import numpy as np
from numpy.typing import NDArray

from ritmelli.audio.core.deck import Deck
from ritmelli.audio.feeder import Feed, Feeder
from ritmelli.audio.feeder_test import Tape, feeding, opener
from ritmelli.audio.messages import RATE
from ritmelli.audio.waveform import columns
from ritmelli.audio.waveform_test import noise


def read(reads: list[tuple[str, float, NDArray[np.float32]]], blocks: int) -> Feeder:
    deck = Deck(blocks)
    tapes = [Tape(sound, None) for _, _, sound in reads]
    feeder = Feeder(deck, opener(*tapes), blocks, blocks)
    with feeding(feeder):
        for generation, (stream, seconds, _) in enumerate(reads, 1):
            deck.switch(generation, seconds)
            feeder.ask(Feed(generation, stream, seconds))
            assert tapes[generation - 1].closed.wait(1)
    return feeder


def test_the_waveforms_of_the_last_8_streams_stay_and_a_file_has_none() -> None:
    streams = [f"https://{n}" for n in range(9)]
    order = [*streams[:8], streams[0], "a.webm", streams[8]]
    feeder = read([(stream, 0.0, noise(0.04, n)) for n, stream in enumerate(order)], 4)
    kept = [feeder.waveform(stream) is not None for stream in [*streams, "a.webm"]]
    assert kept == [True, False, True, True, True, True, True, True, True, False]


def test_a_read_from_second_10_starts_at_column_300_and_keeps_the_others() -> None:
    first, later = noise(1.5, 1), noise(0.5, 2)
    reads = [("https://a", 0.0, first), ("https://a", 20.0, noise(0.01, 3))]
    feeder = read([*reads, ("https://a", 10.0, later)], 150)
    expected = np.zeros((315, 3), np.uint8)
    expected[:45] = columns(first.mean(axis=1), RATE)
    expected[300:] = columns(later.mean(axis=1), RATE)
    wave = feeder.waveform("https://a")
    assert wave is not None and np.array_equal(wave, expected)
