from ritmelli.kernel import Constant

FREEZE_S = Constant(
    5.0,
    "s",
    why="A stream that froze with its connection open held ffmpeg waiting forever.",
)
EXIT_S = Constant(
    1.0, "s", why="Far longer than ffmpeg takes to exit after its last byte or a kill."
)
