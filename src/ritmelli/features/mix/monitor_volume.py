"""The volume of the music in the headphones, apart from what the game hears. Past either
end it is that end, and it is saved.
As the mon_vol of POST /api/settings in `server.py:2212-2223` of `v0.7.0`."""

from dataclasses import dataclass, replace

from ritmelli.audio.effects import SetMonitorGain
from ritmelli.features.mix.state import MixState
from ritmelli.kernel import Command, Outcome, Result, Role, State, command
from ritmelli.storage.effects import SaveSettings


@dataclass(frozen=True)
class MonitorVolumeSet(Result):
    level: float


@command(roles={Role.PC, Role.PHONE}, example={"level": 0.3})
@dataclass(frozen=True)
class MonitorVolume(Command):
    """level is the volume from 0 to 1."""

    level: float

    def apply(self, state: State, /) -> Outcome[MonitorVolumeSet]:
        level = min(1.0, max(0.0, self.level))
        return Outcome(
            state.put(replace(state[MixState], monitor_volume=level)),
            effects=(SetMonitorGain(level), SaveSettings("mix.monitor_volume", level)),
            result=MonitorVolumeSet(level),
        )
