import math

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
REACH = Constant(
    math.log2(1.05),
    "octaves",
    why="The farthest the start of a similar track may sit above or below the end of"
    " the track before it for the transition to match their beats: it stretches the"
    " next track up to 5% and no further. v0.7.0 also sped the outgoing track up to"
    " 2%, which the transition of this line does not do.",
)
SAME_ARTIST = Constant(
    10.0,
    "cost",
    why="Above any cost of a tempo, which stays under 4: a similar track of the"
    " artist of the track before it goes next only when no other one is left, as in"
    " v0.7.0.",
)
