from ritmelli.kernel import Constant

STOP_S = Constant(
    5,
    "s",
    why="Far longer than a stopped child takes to exit: one still alive by then is"
    " stuck, and is killed.",
)
