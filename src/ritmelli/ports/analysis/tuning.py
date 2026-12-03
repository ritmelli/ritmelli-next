from ritmelli.kernel import Constant

ANALYZE_S = Constant(
    180.0,
    "s",
    why="One child runs at a time: past this, a child that hangs dies and the next"
    " record gets its turn. v0.7.0 gave its tempo child the same.",
)
