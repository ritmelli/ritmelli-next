from ritmelli.kernel import Constant

COVER_STEP = Constant(
    2.0, "s", why="One cover lookup at a time, so the shelf goes slowly, as in v0.7.0."
)
COVER_RETRY = Constant(
    60.0, "s", why="A lookup that failed waits this long for the next, as in v0.7.0."
)
RETRY = Constant(
    1.0,
    "s",
    why="While the transition is planned or the autoplay measures a track, the library"
    " looks again this often for the record that played its listen, and measures it"
    " once both are done, as in v0.7.0.",
)
FAILED_AGAIN_AFTER = Constant(
    600.0,
    "s",
    why="A record whose analysis failed waits this long before it can be asked again,"
    " as v0.7.0 did. Sooner, a file that fails each time takes the one analysis child"
    " of the app again and again.",
)
