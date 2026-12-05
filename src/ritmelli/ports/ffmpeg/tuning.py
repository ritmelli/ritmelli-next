from ritmelli.kernel import Constant

FREEZE_S = Constant(
    5.0,
    "s",
    why="A stream that froze with its connection open held ffmpeg waiting forever.",
)
EXIT_S = Constant(
    1.0, "s", why="Far longer than ffmpeg takes to exit after its last byte or a kill."
)
MEASURE_S = Constant(600.0, "s", why="A hung read ends its measure, as in v0.7.0.")
WAVE_RATE = Constant(
    12000,
    "Hz",
    why="Twice the end of the waveform's bands: the least work that keeps them whole.",
)
