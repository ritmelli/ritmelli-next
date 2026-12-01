"""Shut the app down, as closing its window does: the window closes, and the event streams
end. Only the pc, since only the pc turns it back on.
As `server.py:2360-2372` of `v0.7.0`."""

from dataclasses import dataclass, replace

from ritmelli.features.window.state import WindowState
from ritmelli.kernel import Command, Outcome, Result, Role, State, command
from ritmelli.ports.window.effects import CloseWindow


@command(roles={Role.PC}, example={})
@dataclass(frozen=True)
class Shutdown(Command):
    def apply(self, state: State, /) -> Outcome[Result]:
        return Outcome(
            state.put(replace(state[WindowState], closing=True)),
            effects=(CloseWindow(),),
        )
