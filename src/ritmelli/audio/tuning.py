from ritmelli.kernel import Constant

AHEAD = Constant(200, "blocks", why="About 2 s of a file decoded ahead of the sound.")
STREAM_AHEAD = Constant(
    3000,
    "blocks",
    why="About 30 s of a stream: it outlasts a stream that freezes, its one"
    " reconnection and a new address, with no gap.",
)
