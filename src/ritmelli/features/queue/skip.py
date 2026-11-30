"""Skip: the first entry of the queue goes on the deck, and the track that leaves the deck
goes to the end of the history. The reply waits for the deck to start and gives the track
that plays. Two skips in a row skip two entries. With an empty queue, the deck stops, its
track goes to the history, and the reply says it stopped. With an empty queue and nothing
on the deck, skip refuses.
"""

from dataclasses import dataclass

from ritmelli.features.playback.ops.load import load
from ritmelli.features.playback.ops.started import NowPlaying
from ritmelli.features.playback.ops.stopped import stopped
from ritmelli.features.playback.state import PlaybackState, Track
from ritmelli.features.queue.ops.advance import advance
from ritmelli.features.queue.ops.retire import retire
from ritmelli.kernel import (
    Command,
    Constant,
    Outcome,
    Rejected,
    Result,
    Role,
    State,
    command,
)


@dataclass(frozen=True)
class Stopped(Result):
    stopped: bool


@command(roles={Role.PC, Role.PHONE, Role.REMOTE}, example={})
@dataclass(frozen=True)
class Skip(Command):
    TIMEOUT = Constant(20.0, "s", why="Resolving a stream tries three times.")

    def apply(self, state: State, /) -> Outcome[NowPlaying | Stopped]:
        advanced = advance(state)
        if advanced is not None:
            state, entry = advanced
            state, resolve = load(state, Track(entry.ref, entry.title))
            return Outcome(state, reply_on=resolve)
        if state[PlaybackState].track is None:
            return Outcome(state, rejected=Rejected("queue.empty"))
        state, stop = stopped(retire(state))
        return Outcome(state, effects=(stop,), result=Stopped(stopped=True))
