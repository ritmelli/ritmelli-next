from ritmelli.kernel.constant import Constant

HEADROOM_BLOCKS = Constant(
    3, "blocks", why="Covers a 6 ms lap at a track change plus an 11 ms collection."
)
RING_RETRY_S = Constant(
    1.0, "s", why="The ring exists only while a microphone with the filter is in use."
)
CATCH_UP_S = Constant(
    0.2, "s", why="Back from a reader or a late lap, the sound renders on from now."
)
LAP_SLEEP_S = Constant(
    0.002, "s", why="Well inside a block of 10 ms; the 1 ms timer wakes it on time."
)
MIC_MAX = Constant(
    8, "blocks", why="Never more than about 80 ms of delay in the voice."
)
VOICE_ALIVE_S = Constant(
    0.2,
    "s",
    why="The microphone the app opens already carries the music while the filter runs.",
)
AHEAD = Constant(200, "blocks", why="About 2 s of a file decoded ahead of the sound.")
STREAM_AHEAD = Constant(
    3000, "blocks", why="About 30 s of a stream: it outlasts a freeze and a reconnect."
)
