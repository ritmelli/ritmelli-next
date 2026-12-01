from ritmelli.audio.effects import PositionRead
from ritmelli.features.library.ops.stopped_at import stopped_at
from ritmelli.kernel import Outcome, Result, State, on


@on(PositionRead)
def position_read(state: State, event: PositionRead, /) -> Outcome[Result]:
    ref = event.of.tag.removeprefix("save:")
    return Outcome(*stopped_at(state, ref, event.seconds))
