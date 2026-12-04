from ritmelli.kernel.constant import Constant

BATCH = Constant(
    3840, "frames", why="80 ms at 48 kHz: what the converter turns at a time."
)
SEAM_S = Constant(
    0.3,
    "s",
    why="The future the model sees, so the voice comes out this late past a batch.",
)
PITCH_FLOOR = Constant(
    0.1,
    "confidence",
    why="A frame at or under it has no pitch: breath and whisper do not become a note.",
)
RISE_DB = Constant(
    12.0, "dB", why="The most the loudness match lifts the converted voice."
)
FALL_DB = Constant(
    24.0, "dB", why="The most the loudness match lowers the converted voice."
)
MATCH_SMOOTHING = Constant(
    0.4, "per block", why="The gain gets where the match wants it in about 20 ms."
)
MEAN_BLOCKS = Constant(
    2,
    "blocks",
    why="The powers the match compares are means of about 2 blocks of 10 ms.",
)
CUSHION_MS = Constant(
    120,
    "ms",
    why="Silence in front of the first converted batch: a late batch plays it, not a gap.",
)
HOLD_S = Constant(
    0.1,
    "s",
    why="The first batch waits this long at most for a filter to start on the cushion.",
)
STALL_S = Constant(
    1.0,
    "s",
    why="A batch in flight and none ready this long: the converter is stuck in the card.",
)
