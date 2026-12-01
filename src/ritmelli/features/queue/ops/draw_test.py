from ritmelli.features.queue.ops.draw import draw


def test_the_next_seed_is_the_first_8_bytes_of_its_sha256_cut_to_63_bits() -> None:
    assert [draw(seed, 10) for seed in (0, 2)] == [
        (0, 6912158355717386040),
        (8, 6085311125352486638),
    ]


def test_the_index_takes_every_place_below_and_none_past_it() -> None:
    assert {draw(seed, 3)[0] for seed in range(30)} == {0, 1, 2}
