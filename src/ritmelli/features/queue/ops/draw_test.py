from ritmelli.features.queue.ops.draw import draw


def test_the_next_seed_is_the_first_8_bytes_of_its_sha256_cut_to_63_bits() -> None:
    assert draw(2, 10) == (8, 6085311125352486638)
