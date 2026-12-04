import pytest

from ritmelli.audio.transition.entry import body, dj_entry, low_intro


def levels(*parts: tuple[float, float]) -> list[tuple[float, int, float]]:
    db = [level for seconds, level in parts for _ in range(round(seconds * 100))]
    return [(block / 100, 480, 10 ** (level / 20)) for block, level in enumerate(db)]


QUIET_30_S = levels((30.0, -40.0), (45.0, 0.0))


def test_a_quiet_intro_comes_in_whole_bars_before_its_body_32_at_most() -> None:
    seventeen_beats = levels((8.3, -40.0), (66.7, 0.0))
    assert dj_entry(seventeen_beats, 0.0, 0.5, 0.5, 1.0, 0.0) == (16, 0.5, 8.5)
    capped = dj_entry(QUIET_30_S, 0.0, 0.77, 0.77, 1.0, 0.0)
    assert capped == pytest.approx((28, 8.47, 30.03))
    assert dj_entry(QUIET_30_S, 0.0, 0.75, 0.75, 1.0, 0.0) == (32, 6.0, 30.0)


def test_a_quiet_start_with_no_body_comes_in_16_beats_before() -> None:
    late = levels((50.0, -40.0), (25.0, 0.0))
    assert dj_entry(late, 0.0, 0.5, 0.5, 1.0, 0.0) == (16, 0.0, None)


def test_an_intro_under_two_bars_comes_in_8_beats_before_from_its_start() -> None:
    five_beats = levels((2.5, -40.0), (72.5, 0.0))
    assert dj_entry(five_beats, 0.0, 0.5, 0.5, 1.0, 0.0) == (8, 0.0, None)
    seven_beats = levels((3.3, -40.0), (71.7, 0.0))
    assert dj_entry(seven_beats, 0.0, 0.5, 0.5, 1.0, 0.0) == (8, 0.0, None)


def test_a_body_counts_up_to_45_s_after_the_start() -> None:
    assert body(levels((45.28, -40.0), (29.72, 0.0)), 0.5) == 45.5
    assert body(levels((45.29, -40.0), (29.71, 0.0)), 0.5) is None


def test_a_body_stays_2_s_near_the_90th_percentile_of_the_level() -> None:
    hits = ((5.0, -40.0), (2.2, 0.0), (2.8, -40.0), (2.7, 0.0), (7.3, -40.0))
    louder_end = ((48.0, 0.0), (7.0, 6.0))
    assert body(levels(*hits, *louder_end), 0.0) == 10.22


def test_only_a_quiet_start_comes_in_under_the_outgoing_track_8_beats_early() -> None:
    quiet = levels((4.0, -40.0), (71.0, 0.0))
    assert low_intro(quiet, 0.0, 4.22 / 8)
    assert not low_intro(quiet, 0.0, 0.53)
    assert not low_intro(levels((5.0, -10.0), (70.0, 0.0)), 0.0, 0.5)
    assert not low_intro(levels((1.5, -40.0), (73.5, 0.0)), 0.0, 0.1)
