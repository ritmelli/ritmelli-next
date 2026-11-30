"""Skip: the first entry of the queue goes on the deck, and the track that leaves the deck
goes to the end of the history. The reply waits for the deck to start and gives the track
that plays. An empty queue refuses. Two skips in a row skip two entries.
"""

from dataclasses import dataclass

from ritmelli.features.playback.ops.started import NowPlaying
from ritmelli.features.queue.ops.advance import advance
from ritmelli.features.queue.state import QueueState
from ritmelli.kernel import Command, Constant, Outcome, Rejected, Role, State, command


@command(roles={Role.PC, Role.PHONE, Role.REMOTE}, example={})
@dataclass(frozen=True)
class Skip(Command):
    TIMEOUT = Constant(20.0, "s", why="Resolving a stream tries three times.")

    def apply(self, state: State, /) -> Outcome[NowPlaying]:
        items = state[QueueState].items
        if not items:
            return Outcome(state, rejected=Rejected("queue.empty"))
        state, resolve = advance(state, items[0])
        return Outcome(state, reply_on=resolve)
