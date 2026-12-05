from ritmelli.kernel import Constant

MEASURE_AFTER = Constant(
    31.0,
    "s",
    why="v0.7.0 measured a tempo 30 s after a new track on the deck. One second more"
    " lets the listen of the library, which starts with the same track, ask first for"
    " a record of the shelf on the deck: two timers of the same length fire in either"
    " order on Windows. A pause or a seek in the first seconds of the record moves its"
    " listen later, and then the autoplay asks first. Skipping from track to track"
    " measures nothing.",
)
RETRY = Constant(
    1.0,
    "s",
    why="While the library measures a record or the transition is planned, the"
    " autoplay looks again this often, as v0.7.0 did.",
)
FAILED_AGAIN_AFTER = Constant(
    600.0,
    "s",
    why="A measure that failed, on a stream that was down or a network that dropped,"
    " is asked again after this, as v0.7.0 did. Sooner, a stream that stays down"
    " takes the one analysis child of the app again and again. A failed lookup of the"
    " album track of a similar clip waits as long, as in v0.7.0.",
)
