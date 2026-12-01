"""Dismiss the welcome, and it never shows again. Until then it shows on the pc while
the shelf is empty. As `server.py:2343-2346` of `v0.7.0`."""

from dataclasses import dataclass, replace

from ritmelli.features.window.state import WindowState
from ritmelli.kernel import Command, Outcome, Result, Role, State, command
from ritmelli.storage.effects import SaveSettings


@command(roles={Role.PC}, example={})
@dataclass(frozen=True)
class DismissWelcome(Command):
    def apply(self, state: State, /) -> Outcome[Result]:
        return Outcome(
            state.put(replace(state[WindowState], welcome_seen=True)),
            effects=(SaveSettings("window.welcome_seen", True),),
        )
