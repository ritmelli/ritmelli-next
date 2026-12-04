from ritmelli.audio.transition.beats import last_beat, ratio


def test_the_next_track_runs_at_half_or_double_its_tempo_when_that_is_nearer() -> None:
    assert ratio(0.857, 0.4285) == 1.0
    assert ratio(0.4285, 0.857) == 1.0


def test_a_tail_of_3_s_at_most_is_left_behind_in_a_hard_ending() -> None:
    assert last_beat(0.0, 0.5, 0.0, 10.0, 7.0) == 14
    assert last_beat(0.0, 0.5, 0.0, 10.5, 7.0) == 21


def test_the_next_track_comes_in_1_s_before_the_end_of_the_sound_at_most() -> None:
    assert last_beat(0.0, 0.5, 1.5, 7.0, 7.0) == 15
