from dataclasses import dataclass

from ritmelli.kernel import Outcome, Result, State, on
from ritmelli.sources.effects import Hit, TracksFound


@dataclass(frozen=True)
class Found(Result):
    hits: tuple[Hit, ...]


@on(TracksFound)
def tracks_found(state: State, event: TracksFound, /) -> Outcome[Found]:
    return Outcome(state, result=Found(event.hits))
