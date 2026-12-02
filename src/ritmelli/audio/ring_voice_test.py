import numpy as np
import pytest
from numpy.typing import NDArray

from ritmelli.audio.ring import Layout, Ring
from ritmelli.audio.ring_test import Recording, opened
from ritmelli.audio.ring_test import text as text

SEQLOCK = {
    "a writer fell while the seq was odd": (0xFFFFFFFF, 1, 2),
    "the seq wraps past 0": (0xFFFFFFFE, 0xFFFFFFFF, 2),
}


def spans(
    views: tuple[NDArray[np.float32], ...], voice: NDArray[np.float32]
) -> list[tuple[int, int]]:
    return [
        ((view.ctypes.data - voice.ctypes.data) // voice.itemsize, len(view))
        for view in views
    ]


def test_each_voice_read_starts_at_the_open_moves_on_and_nothing_new_gives_no_view(
    text: str,
) -> None:
    _, record = opened(text)
    record["voz_escrito"], record["fx_escrito"] = 7, 3
    ring = Ring(record.view(np.uint8), Layout.parse(text), lambda: 0)
    voice = record["voz"][0]
    record["voz_taxa"], record["voz_escrito"], record["fx_escrito"] = 44100, 100, 40
    views, rate = ring.voice()
    assert (spans(views, voice), rate) == ([(7, 93)], 44100)
    assert spans(ring.voice_fx(), record["voz_fx"][0]) == [(3, 37)]
    assert (ring.voice()[0], ring.voice_fx()) == ((), ())


def test_a_voice_too_far_behind_or_counted_back_skips_and_a_whole_ring_wraps_in_order(
    text: str,
) -> None:
    ring, record = opened(text)
    voice = record["voz"][0]
    record["voz_escrito"] = len(voice) + 1
    assert ring.voice()[0] == ()
    record["voz_escrito"] = 2 * len(voice) + 1
    assert spans(ring.voice()[0], voice) == [(1, len(voice) - 1), (0, 1)]
    record["voz_escrito"] = 5
    assert ring.voice()[0] == ()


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
    record["preset_seq"] = 6
    refused = f"^a preset of {size + 1} bytes, the ring takes {size}$"
    with pytest.raises(ValueError, match=refused):
        ring.preset(bytes(size + 1))
    assert ring.preset(bytes(size)) == 8


def test_the_preset_state_is_the_seq_the_filter_read_and_its_error(text: str) -> None:
    ring, record = opened(text)
    record["preset_feito"], record["preset_erro"] = 8, 3
    assert ring.preset_state() == (8, 3)
