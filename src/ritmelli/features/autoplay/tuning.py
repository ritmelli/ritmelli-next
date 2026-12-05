from ritmelli.kernel import Constant

MEASURE_AFTER = Constant(
    30.0,
    "s",
    why="A tempo is measured this long after the autoplay asks for similar tracks,"
    " which each new track on the deck does: skipping from track to track measures"
    " nothing, as in v0.7.0.",
)
RETRY = Constant(
    1.0,
    "s",
    why="While the library measures a record or the transition is planned, the"
    " autoplay looks again this often, as v0.7.0 did.",
)
