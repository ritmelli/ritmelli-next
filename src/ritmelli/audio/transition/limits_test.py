import numpy as np

from ritmelli.audio.messages import BLOCK, RATE
from ritmelli.audio.transition.beats import phase_excerpt_start, ramp_out
from ritmelli.audio.transition.choice import Choice, choice
from ritmelli.audio.transition.ending import Ending, beginning, ending
from ritmelli.audio.transition.handover import Handover, handover
from ritmelli.audio.transition.tuning import (
    OUT_SPEED_MAX,
    PHASE_BEFORE_S,
    PHASE_MIN_S,
    SILENCE,
)

STARTS = np.arange(100) * BLOCK / RATE
QUIET = 10 ** (-48.5 / 20)
HEARD = 10 ** (-47.5 / 20)


def test_a_handover_inside_the_headroom_is_refused_and_after_the_file_waits() -> None:
    assert handover(STARTS, 1.0, 0.25) == Handover(None, 0, 0)
    assert handover(STARTS, 1.0, 0.3) == Handover(0.3, 0, 0)
    assert handover(STARTS, 1.0, 1.0) == Handover(1.0, 0, 0)
    assert handover(STARTS, 1.0, 1.025) == Handover(1.02, 2, 240)


def test_a_drop_from_1_5_s_fades_and_overlaps_8_s_at_most() -> None:
    assert choice(Ending(100.0, 90.0, 91.5)) == Choice(100.0, 1.5, True, 90.0, 1.5)
    assert choice(Ending(100.0, 80.0, 92.0)) == Choice(100.0, 12.0, True, 84.0, 8.0)


def test_the_drop_starts_where_the_level_leaves_its_90th_percentile() -> None:
    db = np.concatenate([np.linspace(-30, -10, 100), np.linspace(-10, -25, 50)])
    levels = [(block / 100, 480, rms) for block, rms in enumerate(10 ** (db / 20))]
    assert ending(levels) == Ending(1.5, 1.2, 1.5)
    stop = [*levels, *[((150 + i) / 100, 480, 0.0) for i in range(5)], (1.55, 480, 0.1)]
    assert ending(stop) == Ending(1.56, 1.2, 1.56)


def test_a_tail_with_no_sound_has_no_ending() -> None:
    assert ending([]) is None
    assert ending([(0.0, 480, SILENCE)] * 10) is None


def test_a_track_begins_at_its_first_block_above_minus_48_dbfs() -> None:
    levels = [(0.0, 480, QUIET), (0.01, 480, SILENCE), (0.02, 480, HEARD)]
    assert beginning(levels) == 0.02
    assert beginning([(5.0, 480, QUIET)]) == 0.0


def test_the_outgoing_beat_is_placed_after_the_ramp_on_4_s_at_least() -> None:
    turn = 100.0
    for speed in (1 + OUT_SPEED_MAX, 1 - OUT_SPEED_MAX):
        frames, start = ramp_out(speed, turn)
        ends = start + BLOCK / RATE + frames * (1 + speed) / 2 / RATE
        swap = frames + round((turn - ends) * RATE / speed)
        before = frames + round((turn - PHASE_BEFORE_S - ends) * RATE / speed)
        begins = phase_excerpt_start(before, swap)
        assert begins >= frames
        assert swap - begins >= PHASE_MIN_S * RATE
