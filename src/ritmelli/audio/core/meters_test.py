from dataclasses import FrozenInstanceError

import numpy as np

from ritmelli.audio.core.meters import Headroom, Laps, Levels, Meter


def test_a_level_falls_by_the_decay_in_a_block_with_no_new_sound() -> None:
    levels = Levels(0.5)
    for key in levels.now:
        levels.hear(key, np.full((480, 2), 0.25, np.float32))
        levels.hear(key, np.zeros((480, 2), np.float32))
    assert levels.now == {"track": 0.125, "mic": 0.125, "out": 0.125}


def test_the_longest_lap_is_kept_apart_and_not_capped_by_the_last_bucket() -> None:
    laps = Laps(200)
    laps.add(0.0005)
    assert laps.max_ms == 0.5
    laps.add(0.25)
    laps.add(0.002)
    assert laps.counts[199] == 1
    assert laps.max_ms == 250


def test_the_p99_9_is_the_bucket_where_the_running_count_reaches_999_in_1000() -> None:
    laps = Laps(200)
    for seconds, times in ((0.002, 9985), (0.006, 5), (0.25, 10)):
        for _ in range(times):
            laps.add(seconds)
    assert laps.percentile(0.999) == 6


def test_the_least_headroom_is_in_ms_at_48_khz() -> None:
    headroom = Headroom(48000)
    headroom.seen(480)
    headroom.seen(1440)
    assert headroom.min_ms == 10.0


def test_a_dry_out_counts_only_at_zero_frames() -> None:
    headroom = Headroom(48000)
    assert (headroom.seen(1), headroom.seen(0)) == (False, True)
    assert headroom.dry_outs == 1


def test_the_meter_is_frozen_so_a_reader_never_sees_half_of_one() -> None:
    meter = Meter(
        frame=0,
        seconds=0.0,
        aired=0,
        out_seconds=0.0,
        track=0.0,
        mic=0.0,
        out=0.0,
        ring=False,
        readers=0,
        headroom_min_ms=None,
        dry_outs=0,
        lap_max_ms=0.0,
    )
    try:
        delattr(meter, "frame")
    except FrozenInstanceError:
        return
    raise AssertionError
