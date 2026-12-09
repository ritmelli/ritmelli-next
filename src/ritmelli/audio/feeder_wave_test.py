import numpy as np
import pytest

from ritmelli.audio.core.deck import Deck
from ritmelli.audio.feeder import Feed, Feeder
from ritmelli.audio.feeder_keep_test import Polls
from ritmelli.audio.feeder_order_test import INSIDE
from ritmelli.audio.feeder_test import Tape, feeding, opener
from ritmelli.audio.messages import RATE
from ritmelli.audio.waveform import Waveforms, columns
from ritmelli.audio.waveform_test import noise


def read(reads: list[tuple[str, float, Tape]], blocks: int) -> Waveforms:
    deck, waves = Deck(blocks), Waveforms()
    feeder = Feeder(
        deck, opener(*[tape for _, _, tape in reads]), blocks, blocks, {}, waves
    )
    with feeding(feeder):
        for generation, (stream, seconds, tape) in enumerate(reads, 1):
            deck.switch(generation, seconds)
            feeder.ask(Feed(generation, stream, seconds, False, False))
            assert tape.closed.wait(1)
    return waves


def test_the_waveforms_of_the_last_8_streams_stay_and_a_file_has_none() -> None:
    streams = [f"https://{n}" for n in range(9)]
    order = [*streams[:8], streams[0], "a.webm", streams[8]]
    reads = [
        (stream, 0.0, Tape(noise(0.04, n), None)) for n, stream in enumerate(order)
    ]
    waves = read(reads, 4)
    kept = [waves.get(stream) is not None for stream in [*streams, "a.webm"]]
    assert kept == [True, False, True, True, True, True, True, True, True, False]


def test_a_read_from_second_10_starts_at_column_300_and_keeps_the_others() -> None:
    first, later = noise(1.5, 1), noise(0.5, 2)
    waves = read(
        [
            ("https://a", 10.0, Tape(later, None)),
            ("https://a", 20.01, Tape(noise(0.01, 3), None)),
            ("https://a", 0.0, Tape(first, OSError("the stream dropped"))),
        ],
        150,
    )
    expected = np.zeros((315, 3), np.uint8)
    expected[:45] = columns(first.mean(axis=1), RATE)
    expected[300:] = columns(later.mean(axis=1), RATE)
    wave = waves.get("https://a")
    assert wave is not None and np.array_equal(wave, expected)


def test_a_pass_from_0_writes_its_columns_from_column_0() -> None:
    first, later = noise(0.1, 1), noise(0.1, 2)
    last = Tape(first[:0], None)
    deck, waves = Deck(20), Waveforms()
    deck.switch(1, 10.0)
    feeder = Feeder(
        deck, opener(Tape(later, None), Tape(first, None), last), 20, 20, {}, waves
    )
    with feeding(feeder):
        feeder.ask(Feed(1, "https://a", 10.0, False, True))
        assert last.closed.wait(1)
    expected = np.zeros((303, 3), np.uint8)
    expected[:3] = columns(first.mean(axis=1), RATE)
    expected[300:] = columns(later.mean(axis=1), RATE)
    wave = waves.get("https://a")
    assert wave is not None and np.array_equal(wave, expected)


def test_a_stream_cued_inside_a_block_keeps_the_columns_of_its_whole_audio(
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    polls, deck, audio = Polls(monkeypatch), Deck(400), noise(3.0, 1)
    tape, waves = Tape(audio, None), Waveforms()
    feeder = Feeder(deck, opener(tape), 400, 400, {}, waves)
    with feeding(feeder):
        feeder.prepare(Feed(1, "https://b", 0.0, False, False), 60)
        assert polls.began.wait(1)
        feeder.cue(1, INSIDE / RATE)
        deck.switch(1, INSIDE / RATE)
        assert tape.closed.wait(1)
    wave = waves.get("https://b")
    assert wave is not None and np.array_equal(wave, columns(audio.mean(axis=1), RATE))


def test_a_stream_cued_inside_a_block_after_its_last_frame_keeps_its_whole_measure(
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    polls, deck, tape = Polls(monkeypatch), Deck(200), Tape(noise(1.0, 1), None)
    measures: dict[str, tuple[float, bool]] = {}
    feeder = Feeder(deck, opener(tape), 200, 200, measures)
    with feeding(feeder):
        feeder.prepare(Feed(1, "https://b", 0.0, True, False), 100)
        assert polls.began.wait(1)
        feeder.cue(1, INSIDE / RATE)
        deck.switch(1, INSIDE / RATE)
        assert tape.closed.wait(1)
    assert [whole for _, whole in measures.values()] == [True]


def test_a_tagged_stream_keeps_its_waveform_under_its_tag_across_urls() -> None:
    first, later = noise(1.0, 1), noise(0.5, 2)
    tapes = (Tape(first, None), Tape(later, None))
    deck, waves = Deck(150), Waveforms()
    feeder = Feeder(deck, opener(*tapes), 150, 150, {}, waves)
    with feeding(feeder):
        deck.switch(1, 0.0)
        feeder.ask(Feed(1, "https://a?sig=1", 0.0, False, False, "youtube:abc"))
        assert tapes[0].closed.wait(1)
        deck.switch(2, 10.0)
        feeder.ask(Feed(2, "https://a?sig=2", 10.0, False, False, "youtube:abc"))
        assert tapes[1].closed.wait(1)
    expected = np.zeros((315, 3), np.uint8)
    expected[:30] = columns(first.mean(axis=1), RATE)
    expected[300:] = columns(later.mean(axis=1), RATE)
    wave = waves.get("youtube:abc")
    assert wave is not None and np.array_equal(wave, expected)
    assert waves.get("https://a?sig=1") is None
