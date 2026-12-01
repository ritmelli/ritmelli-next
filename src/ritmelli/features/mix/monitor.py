"""Hear the music in the headphones, or not. It is saved.
As the monitor_on of POST /api/settings in `server.py:2226-2228` of `v0.7.0`."""

from dataclasses import dataclass, replace

from ritmelli.audio.effects import SetMonitor
from ritmelli.features.mix.state import MixState
from ritmelli.kernel import Command, Outcome, Result, Role, State, command
from ritmelli.storage.effects import SaveSettings


@command(roles={Role.PC, Role.PHONE}, example={"on": False})
@dataclass(frozen=True)
class Monitor(Command):
    """on is whether the music plays in the headphones."""

    on: bool

    def apply(self, state: State, /) -> Outcome[Result]:
        return Outcome(
            state.put(replace(state[MixState], monitor=self.on)),
            effects=(SetMonitor(self.on), SaveSettings("mix.monitor", self.on)),
        )
