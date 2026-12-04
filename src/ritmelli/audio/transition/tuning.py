from ritmelli.kernel.constant import Constant

OVERLAP_MAX_S = Constant(8.0, "s", why="The longest overlap, the one of a fade-out.")
HARD_OVERLAP_S = Constant(
    0.25, "s", why="A hard ending overlaps only as much as keeps a click away."
)
SILENCE = Constant(
    10 ** (-48 / 20),
    "rms",
    why="A block under it is silence, before and after the sound.",
)
FADE_DB = Constant(
    3.0,
    "dB",
    why="The drop starts where the level falls this far under its usual level.",
)
FADE_MIN_S = Constant(1.5, "s", why="A shorter drop is a hard ending.")
LOW_DB = Constant(
    20.0,
    "dB",
    why="This far under the usual level a fade is over for the ear: its tail is cut.",
)
HEADROOM_S = Constant(
    0.3, "s", why="A plan comes in only while its handover is still this far ahead."
)
LEVELS_MAX = Constant(
    9000,
    "blocks",
    why="90 s, more than the next track decodes ahead: with less, its start fell out of the levels and it came in late.",
)
