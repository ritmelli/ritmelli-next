"""Play queued: the entry leaves the queue and goes on the deck now, and the track that
leaves the deck goes to the history. The reply waits for the deck to start and gives the
track that plays. An entry that already left refuses, and a broken one leaves the queue.
In v0.7.0: comandos.py:195-207, server.py:2136-2141.
"""

from dataclasses import dataclass

from ritmelli.features.playback.ops.load import load
from ritmelli.features.playback.ops.started import NowPlaying
from ritmelli.features.playback.state import Track
from ritmelli.features.queue.ops.advance import advance
from ritmelli.features.queue.skip import Skip
from ritmelli.kernel import Command, Outcome, Rejected, Role, State, command


@command(roles={Role.PC, Role.PHONE, Role.REMOTE}, example={"qid": "q1"})
@dataclass(frozen=True)
class PlayQueued(Command):
    """qid is the entry of the queue."""

    TIMEOUT = Skip.TIMEOUT

    qid: str

    def apply(self, state: State, /) -> Outcome[NowPlaying]:
        advanced = advance(state, qid=self.qid)
        if advanced is None:
            return Outcome(state, rejected=Rejected("queue.gone"))
        state, entry = advanced
        state, resolve = load(state, Track(entry.ref, entry.title))
        return Outcome(state, reply_on=resolve)
