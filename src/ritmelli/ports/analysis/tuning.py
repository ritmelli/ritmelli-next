from ritmelli.kernel import Constant

ANALYZE_S = Constant(
    180.0,
    "s",
    why="One child runs at a time: past this, a child that hangs dies and the next"
    " record gets its turn. v0.7.0 gave its tempo child the same.",
)
START_READ_S = Constant(
    25.0,
    "s",
    why="The start of a record is read this far: where its sound starts and"
    " GRID_S after that.",
)
END_READ_S = Constant(
    45.0,
    "s",
    why="The end of a record is read this far back: the drop of its fade-out,"
    " GRID_S before the drop and the usual level around them.",
)
DURATION_SLACK_S = Constant(
    2.0,
    "s",
    why="The end of a stream is read this far past its duration: YouTube gives the"
    " duration in whole seconds.",
)
