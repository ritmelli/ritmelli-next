from ritmelli.kernel import Constant

LIST_TRIES = Constant(
    3,
    "tries",
    why="PortAudio sometimes does not see a device yet when the Windows list has it.",
)
READER_LOST_S = Constant(
    10.0,
    "s",
    why="A filter that Windows sets up again by itself reads again before this.",
)
READER_AGAIN_S = Constant(30.0, "s", why="Each reopen cuts about 90 ms of the sound.")
READER_REOPENS = Constant(
    3, "reopens", why="With no reader, the music still plays in the headphones."
)
