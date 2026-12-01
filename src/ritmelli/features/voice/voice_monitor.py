"""Monitor one's own voice: it plays in the headphones with its effect, also when the
voice is muted. Without headphones nothing plays. Not saved: the app starts with it off.
See the voice_monitor of POST /api/settings in `server.py:2226-2228` of `v0.7.0` and
`engine.py:1908-1911` of `v0.7.0`.
"""

from dataclasses import dataclass, replace

from ritmelli.audio.effects import SetVoiceMonitor
from ritmelli.features.voice.state import VoiceState
from ritmelli.kernel import Command, Outcome, Result, Role, State, command


@command(roles={Role.PC, Role.PHONE}, example={"on": True})
@dataclass(frozen=True)
class VoiceMonitor(Command):
    """on is true to hear one's own voice in the headphones, and false to stop."""

    on: bool

    def apply(self, state: State, /) -> Outcome[Result]:
        return Outcome(
            state.put(replace(state[VoiceState], monitor=self.on)),
            effects=(SetVoiceMonitor(self.on),),
        )
