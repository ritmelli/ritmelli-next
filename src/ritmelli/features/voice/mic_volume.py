"""The voice level: the level of the microphone in use, in the sound settings of
Windows. Windows keeps it, so the app saves nothing, and a change made in Windows
shows here.
See the mic_vol of POST /api/settings in `server.py:2224-2225` of `v0.7.0` and
`engine.py:1586-1596` of `v0.7.0`.
"""

from dataclasses import dataclass, replace

from ritmelli.features.voice.state import VoiceState
from ritmelli.kernel import Command, Outcome, Result, Role, State, command
from ritmelli.ports.win_volume.effects import SetMicVolume


@command(roles={Role.PC, Role.PHONE}, example={"level": 0.5})
@dataclass(frozen=True)
class MicVolume(Command):
    """level is from 0 to 1, and past either end it is that end."""

    level: float

    def apply(self, state: State, /) -> Outcome[Result]:
        level = min(1.0, max(0.0, self.level))
        return Outcome(
            state.put(replace(state[VoiceState], mic_volume=level)),
            effects=(SetMicVolume(level),),
        )
