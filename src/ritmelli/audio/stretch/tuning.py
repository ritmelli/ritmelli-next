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
    why="The next track eases back to its own tempo by 0.1% a second on average: 3.5% back in a few seconds sounded like braking.",
)
RAMP_MIN_S = Constant(
    8.0,
    "s",
    why="The return ramp takes at least this long, less the few ms it moves to end on a block start.",
)
