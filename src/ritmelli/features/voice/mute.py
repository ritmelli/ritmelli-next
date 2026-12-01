"""Mute: the voice stops going to the game, and the music goes on. One's own voice still
plays in the headphones, to try an effect away from the game. Not saved: the app starts
with the voice on.
See the mic_mute of POST /api/settings in `server.py:2226-2228` of `v0.7.0` and
`engine.py:1904-1908` of `v0.7.0`.
"""

from dataclasses import dataclass, replace

from ritmelli.audio.effects import MuteVoice
from ritmelli.features.voice.state import VoiceState
from ritmelli.kernel import Command, Outcome, Result, Role, State, command


@command(roles={Role.PC, Role.PHONE}, example={"on": True})
@dataclass(frozen=True)
class Mute(Command):
    """on is true to mute the voice, and false to send it to the game again."""

    on: bool

    def apply(self, state: State, /) -> Outcome[Result]:
        return Outcome(
            state.put(replace(state[VoiceState], muted=self.on)),
            effects=(MuteVoice(self.on),),
        )
