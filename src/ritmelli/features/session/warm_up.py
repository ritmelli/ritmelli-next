"""Someone is about to ask for a track: the connections to YouTube idle for over 180 s
are renewed, and the process that resolves streams opens if it is not running, so the
request finds them ready. It answers at once.
As the POST /api/aquece in `server.py:2044-2053` of `v0.7.0`."""

from dataclasses import dataclass

from ritmelli.kernel import Command, Outcome, Result, Role, State, command
from ritmelli.sources.effects import WarmSources


@command(roles={Role.PC, Role.REMOTE}, example={})
@dataclass(frozen=True)
class WarmUp(Command):
    def apply(self, state: State, /) -> Outcome[Result]:
        return Outcome(state, effects=(WarmSources(),))
