from ritmelli.features.voice.ops.effect import Stage
from ritmelli.features.voice.ops.latency import latency_ms

GAIN = Stage("gain", {"db": -4})


def pitch(window: int) -> Stage:
    return Stage("pitch", {"semitones": 4, "window": window, "crossfade": window / 2})


def half_band(taps: int, doublings: int) -> Stage:
    return Stage(
        "half_band_distortion", {"drive_db": 18, "doublings": doublings, "taps": taps}
    )


def test_a_pitch_stage_delays_three_quarters_of_its_window() -> None:
    assert latency_ms((pitch(1024),)) == 16
    assert latency_ms((pitch(64000),)) == 1000


def test_a_half_band_distortion_delays_its_fir_on_the_way_up_and_down() -> None:
    assert latency_ms((half_band(63, 2),)) == 1
    assert latency_ms((half_band(632, 3),)) == 12
    assert latency_ms((half_band(28, 3),)) == 0


def test_the_other_stages_add_nothing_and_the_sum_rounds_to_the_ms() -> None:
    delay = Stage("delay", {"seconds": 0.28, "feedback": 0.45, "mix": 0.4})
    assert latency_ms((GAIN, delay)) == 0
    assert latency_ms((pitch(1050), GAIN, pitch(1050))) == 33
