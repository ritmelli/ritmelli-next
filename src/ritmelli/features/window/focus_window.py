"""Bring the window to the front, restored when it was minimized. A second start of the
app asks for it. As `server.py:2375-2380` of `v0.7.0`."""

from dataclasses import dataclass

from ritmelli.kernel import Command, Outcome, Result, Role, State, command
from ritmelli.ports.window.effects import RaiseWindow


@command(roles={Role.PC}, example={})
@dataclass(frozen=True)
class FocusWindow(Command):
    def apply(self, state: State, /) -> Outcome[Result]:
        return Outcome(state, reply_on=RaiseWindow())
