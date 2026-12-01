from ritmelli.kernel import Constant

DAY = Constant(
    86400.0, "s", why="The longest video v0.7.0 queues: its waveform is sized by it."
)


def too_long(duration: float | None, /) -> bool:
    return duration is not None and duration > DAY
