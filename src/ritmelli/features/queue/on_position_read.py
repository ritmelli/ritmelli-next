from ritmelli.audio.effects import PositionRead
from ritmelli.features.playback.state import PlaybackState
from ritmelli.features.queue.ops.went_back import WentBack, went_back
from ritmelli.kernel import Constant, Outcome, Rejected, State, on

RESTART = Constant(
    3.0,
    "s",
    why="Past this second of the record, previous starts it over, as in v0.7.0.",
)


@on(PositionRead)
def position_read(state: State, event: PositionRead, /) -> Outcome[WentBack]:
    deck = state[PlaybackState]
    if deck.starting or deck.track is None or deck.track.ref != event.of.tag:
        return Outcome(state, rejected=Rejected("queue.deck_changed"))
    return went_back(state, event.seconds > RESTART)
