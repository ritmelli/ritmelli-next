"""Toggle: a deck that plays or loads pauses as pause does, and any other resumes as
resume does. Two toggles in a row pause and resume, also while the record loads.
As the POST /api/toggle in `server.py:2179-2182` of `v0.7.0` and
`engine.py:3424-3442` of `v0.7.0`, except that an idle deck did nothing there.
"""

from dataclasses import dataclass

from ritmelli.features.playback.ops.paused import paused
from ritmelli.features.playback.ops.resumed import resumed
from ritmelli.features.playback.state import PlaybackState
from ritmelli.kernel import Command, Outcome, Result, Role, State, command


@command(roles={Role.PC, Role.PHONE}, example={})
@dataclass(frozen=True)
class Toggle(Command):
    def apply(self, state: State, /) -> Outcome[Result]:
        if state[PlaybackState].status not in ("playing", "loading"):
            return resumed(state)
        state, effects = paused(state)
        return Outcome(state, effects=effects)
