"""The level of one's own voice in the headphones. It is saved.
See the voice_mon_vol of POST /api/settings in `server.py:2216` of `v0.7.0` and
`server.py:2222-2223` of `v0.7.0`.
"""

from dataclasses import dataclass, replace

from ritmelli.audio.effects import SetVoiceMonitorGain
from ritmelli.features.voice.state import VoiceState
from ritmelli.kernel import Command, Outcome, Result, Role, State, command
from ritmelli.storage.effects import SaveSettings


@dataclass(frozen=True)
class VoiceMonitorVolumeSet(Result):
    level: float


@command(roles={Role.PC, Role.PHONE}, example={"level": 0.5})
@dataclass(frozen=True)
class VoiceMonitorVolume(Command):
    """level is from 0 to 1, and past either end it is that end."""

    level: float

    def apply(self, state: State, /) -> Outcome[VoiceMonitorVolumeSet]:
        level = min(1.0, max(0.0, self.level))
        return Outcome(
            state.put(replace(state[VoiceState], monitor_volume=level)),
            effects=(
                SetVoiceMonitorGain(level),
                SaveSettings("voice.monitor_volume", level),
            ),
            result=VoiceMonitorVolumeSet(level),
        )
