from ritmelli.kernel import Constant

CHANNEL_AFTER = Constant(
    3.0,
    "s",
    why="A track skipped in its first seconds takes no reserve for its channel.",
)
