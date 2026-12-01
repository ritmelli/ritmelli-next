from ritmelli.kernel import Constant

END = Constant(
    0.05, "s", why="A start this far before the end still plays, as in v0.7.0."
)


def clamped(seconds: float, duration: float | None, /) -> float:
    start = max(0.0, seconds)
    if not duration:
        return start
    return min(start, max(0.0, duration - END))
