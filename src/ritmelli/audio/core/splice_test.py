import numpy as np

from ritmelli.audio.core.deck_test import block
from ritmelli.audio.core.splice import Splice


def head(splice: Splice) -> float | None:
    taken = splice.take()
    return None if taken is None else float(taken[0, 0])


def test_a_sealed_splice_plays_in_order_with_the_second_of_each_block() -> None:
    splice = Splice(3)
    for index, second in enumerate((10.0, 10.01, 10.02)):
        splice.write(index, block(index + 1.0), second)
    splice.seal(7, 3)
    assert splice.capacity == 3
    assert splice.start(7) and splice.seconds == 10.0
    played = [(head(splice), splice.seconds) for _ in range(3)]
    assert played == [(1.0, 10.0), (2.0, 10.01), (3.0, 10.02)]


def test_a_splice_read_while_it_is_written_plays_only_after_its_seal() -> None:
    splice = Splice(2)
    assert not splice.start(1)
    splice.write(0, block(1.0), 4.0)
    assert not splice.start(1) and head(splice) is None and splice.seconds == 0.0
    splice.seal(1, 1)
    splice.write(0, block(2.0), 6.0)
    assert not splice.start(1) and not splice.start(2) and head(splice) is None
    splice.seal(2, 1)
    assert splice.start(2) and head(splice) == 2.0


def test_a_start_of_another_generation_plays_nothing() -> None:
    splice = Splice(1)
    splice.write(0, block(1.0), 0.0)
    splice.seal(3, 1)
    assert not splice.start(4) and head(splice) is None
    assert splice.start(3) and head(splice) == 1.0


def test_a_take_past_the_end_gives_none_and_keeps_the_last_second() -> None:
    splice = Splice(3)
    for index in range(3):
        splice.write(index, block(index + 1.0), 20.0 + index)
    splice.seal(1, 2)
    assert splice.start(1)
    assert [head(splice) for _ in range(4)] == [1.0, 2.0, None, None]
    assert splice.seconds == 21.0


def test_a_stop_silences_the_splice_where_it_was() -> None:
    splice = Splice(2)
    splice.write(0, block(1.0), 8.0)
    splice.write(1, block(2.0), 8.01)
    splice.seal(5, 2)
    assert splice.start(5) and head(splice) == 1.0
    splice.stop()
    assert head(splice) is None and splice.seconds == 8.0


def test_a_block_shorter_than_a_whole_block_comes_with_zeros() -> None:
    splice = Splice(1)
    splice.write(0, block(1.0), 0.0)
    splice.write(0, block(2.0)[:100], 0.0)
    splice.seal(1, 1)
    assert splice.start(1)
    taken = splice.take()
    assert taken is not None and taken.dtype == np.float32
    assert (taken[:100] == 2.0).all() and not taken[100:].any()
