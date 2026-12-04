from ritmelli.audio.effects import DeckEnded
from ritmelli.features.playback.ops.ended import ended
from ritmelli.features.queue.ops.retry import retry
from ritmelli.features.queue.ops.went_on import went_on
from ritmelli.features.transition.state import DeckChanged
from ritmelli.kernel import Outcome, Result, State, on


@on(DeckEnded)
def deck_ended(state: State, event: DeckEnded, /) -> Outcome[Result]:
    return (
        retry(state, event.seconds)
        or went_on(state)
        or Outcome(
            ended(state, event.frame, event.seconds),
            events=(DeckChanged(moved=True),),
        )
    )
