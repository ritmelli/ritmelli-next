"""The automatic volume: by the measure of each track, a loud one goes down to one
loudness and a quiet one goes up to it, by 9 dB at most, and the gain moves in a ramp.
It is on in a new install, and it is saved.
As the volume_auto of POST /api/settings in `server.py:2226-2228` of `v0.7.0`."""

from dataclasses import dataclass, replace

from ritmelli.audio.effects import SetAutoLevel
from ritmelli.features.mix.state import MixState
from ritmelli.kernel import Command, Outcome, Result, Role, State, command
from ritmelli.storage.effects import SaveSettings


@command(roles={Role.PC, Role.PHONE}, example={"on": True})
@dataclass(frozen=True)
class AutoLevel(Command):
    """on is whether the automatic volume is on."""

    on: bool

    def apply(self, state: State, /) -> Outcome[Result]:
        return Outcome(
            state.put(replace(state[MixState], auto_level=self.on)),
            effects=(SetAutoLevel(self.on), SaveSettings("mix.auto_level", self.on)),
        )
