"""Shut the app down, as closing its window does: a record of the shelf that plays,
or is paused after it started, keeps the second it stopped at, and then the window
closes. Only the pc, since only the pc turns it back on.
As `server.py:2360-2372` of v0.7.0."""

from dataclasses import dataclass, replace

from ritmelli.audio.effects import ReadPosition
from ritmelli.features.playback.ops.positioned import positioned
from ritmelli.features.window.state import WindowState
from ritmelli.kernel import Command, Outcome, Result, Role, State, command
from ritmelli.ports.window.effects import CloseWindow


@command(roles={Role.PC}, example={})
@dataclass(frozen=True)
class Shutdown(Command):
    def apply(self, state: State, /) -> Outcome[Result]:
        track = positioned(state)
        closing = state.put(replace(state[WindowState], closing=True))
        if track is None:
            return Outcome(closing, effects=(CloseWindow(),))
        return Outcome(closing, reply_on=ReadPosition(track.ref))
