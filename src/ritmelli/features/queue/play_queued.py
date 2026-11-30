"""Play queued: the entry leaves the queue and goes on the deck now, and the track that
leaves the deck goes to the history. The reply waits for the deck to start and gives the
track that plays. An entry that already left refuses, and a broken one leaves the queue.
In v0.7.0: comandos.py:195-207, server.py:2136-2141.
"""

from dataclasses import dataclass

from ritmelli.features.playback.ops.started import NowPlaying
from ritmelli.features.queue.ops.advance import advance
from ritmelli.features.queue.state import QueueState
from ritmelli.kernel import Command, Constant, Outcome, Rejected, Role, State, command


@command(roles={Role.PC, Role.PHONE, Role.REMOTE}, example={"qid": "q1"})
@dataclass(frozen=True)
class PlayQueued(Command):
    """qid is the entry of the queue."""

    TIMEOUT = Constant(20.0, "s", why="Resolving a stream tries three times.")

    qid: str

    def apply(self, state: State, /) -> Outcome[NowPlaying]:
        named = [item for item in state[QueueState].items if item.qid == self.qid]
        if not named:
            return Outcome(state, rejected=Rejected("queue.gone"))
        state, resolve = advance(state, named[0])
        return Outcome(state, reply_on=resolve)
