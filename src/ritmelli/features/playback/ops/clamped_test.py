import pytest

from ritmelli.features.playback.ops.clamped import clamped


@pytest.mark.parametrize(
    ("seconds", "duration", "start"),
    [
        (500.0, 200.0, 199.95),
        (-5.0, 200.0, 0.0),
        (30.0, 0.02, 0.0),
        (500.0, None, 500.0),
    ],
)
def test_a_start_stops_just_before_the_end_and_never_goes_below_zero(
    seconds: float, duration: float | None, start: float
) -> None:
    assert clamped(seconds, duration) == start
