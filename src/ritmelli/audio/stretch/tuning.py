from ritmelli.kernel.constant import Constant

LAG_WINDOW_S = Constant(
    0.5,
    "s",
    why="The Rubber Band delays its output by a few ms: the end of the stretch is lined up with what it stretched over this long.",
)
JOIN_S = Constant(
    0.02,
    "s",
    why="The end crosses back to the resampled audio, at speed 1, so the rest of the track follows with no step.",
)
RAMP_RATE = Constant(
    0.001,
    "per s",
    why="A track changes tempo by 0.1% a second on average, the next one on its way back and the outgoing one before the overlap: 3.5% back in a few seconds sounded like braking.",
)
RAMP_MIN_S = Constant(
    8.0,
    "s",
    why="A ramp takes at least this long. The return ramp can then play up to half a block shorter, to end the splice on a block of the next track.",
)
WARM_S = Constant(
    0.06,
    "s",
    why="The Rubber Band output is aligned with its input but changes in its first ~45 ms: the stretch of the outgoing track starts with this much of the resampled audio.",
)
WARM_JOIN_S = Constant(
    0.02,
    "s",
    why="Then it crosses into the Rubber Band output this fast, with no step from what already played.",
)
