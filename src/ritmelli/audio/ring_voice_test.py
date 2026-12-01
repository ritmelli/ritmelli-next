import numpy as np
import pytest
from numpy.typing import NDArray

from ritmelli.audio.ring_test import Recording, opened
from ritmelli.audio.ring_test import text as text

SEQLOCK = {
    "a writer fell while the seq was odd": (5, 7, 8),
    "the seq wraps past 0": (0xFFFFFFFE, 0xFFFFFFFF, 2),
}


def spans(
    views: tuple[NDArray[np.float32], ...], voice: NDArray[np.float32]
) -> list[tuple[int, int]]:
    return [
        ((view.ctypes.data - voice.ctypes.data) // voice.itemsize, len(view))
        for view in views
    ]


def test_the_voice_read_moves_on_and_one_past_the_end_comes_in_two_views_in_order(
    text: str,
) -> None:
    ring, record = opened(text)
    voice = record["voz"][0]
    record["voz_taxa"], record["voz_escrito"] = 44100, 100
    views, rate = ring.voice()
    assert (spans(views, voice), rate) == ([(0, 100)], 44100)
    assert ring.voice()[0] == ()
    record["voz_escrito"] = len(voice) + 50
    assert spans(ring.voice()[0], voice) == [(100, len(voice) - 100), (0, 50)]


def test_a_voice_past_the_ring_behind_skips_to_the_newest_and_one_ring_is_read(
    text: str,
) -> None:
    ring, record = opened(text)
    voice = record["voz"][0]
    record["voz_escrito"] = len(voice) + 1
    assert ring.voice()[0] == ()
    record["voz_escrito"] = 2 * len(voice) + 1
    assert spans(ring.voice()[0], voice) == [(1, len(voice) - 1), (0, 1)]


def test_the_preset_is_copied_under_an_odd_seq_and_ends_on_an_even_one_never_0(
    text: str,
) -> None:
    ring, record = opened(text)
    fields = ("preset_seq", "preset", "preset_n")
    names = {record[name].ctypes.data: name for name in fields}
    for case, (before, copying, after) in SEQLOCK.items():
        record["preset_seq"] = before
        Recording.writes.clear()
        assert ring.preset(b"\x01\x02\x03") == after, case
        writes = [(names[at], np.asarray(v).tolist()) for at, v in Recording.writes]
        assert writes == [
            ("preset_seq", copying),
            ("preset", [1, 2, 3]),
            ("preset_n", 3),
            ("preset_seq", after),
        ], case


def test_a_preset_past_the_ring_is_refused_and_one_that_fills_it_is_taken(
    text: str,
) -> None:
    ring, record = opened(text)
    size = len(record["preset"][0])
    refused = f"^a preset of {size + 1} bytes, the ring takes {size}$"
    with pytest.raises(ValueError, match=refused):
        ring.preset(bytes(size + 1))
    assert ring.preset(bytes(size)) == 2


def test_the_preset_state_is_the_seq_the_filter_read_and_its_error(text: str) -> None:
    ring, record = opened(text)
    record["preset_feito"], record["preset_erro"] = 8, 3
    assert ring.preset_state() == (8, 3)
