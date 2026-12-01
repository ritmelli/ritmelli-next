"""Stop: the record leaves the deck for the history. Repeat turns off, the error clears
and the quick sounds go silent. As `server.py:2184-2187` of `v0.7.0`."""

from dataclasses import dataclass

from ritmelli.features.playback.ops.stopped import stopped
from ritmelli.features.queue.ops.retire import retire
from ritmelli.kernel import Command, Outcome, Result, Role, State, command


@command(roles={Role.PC, Role.PHONE}, example={})
@dataclass(frozen=True)
class Stop(Command):
    def apply(self, state: State, /) -> Outcome[Result]:
        state, effects = stopped(retire(state))
        return Outcome(state, effects=effects)
