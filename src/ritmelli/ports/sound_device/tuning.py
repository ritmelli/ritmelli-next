from ritmelli.kernel import Constant

WATCH_S = Constant(
    2.0,
    "s",
    why="Windows does not tell when a device connects; the list is read again this often.",
)
