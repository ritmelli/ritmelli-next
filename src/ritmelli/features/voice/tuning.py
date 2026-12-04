from ritmelli.kernel import Constant

READY_S = Constant(
    1.5,
    "s",
    why="READY stays this long on the display of the pedal, as in v0.7.0, and then"
    " the display shows the voice again.",
)
