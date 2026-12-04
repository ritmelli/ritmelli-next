"""Choose the voice effect. Its preset goes to the filter at the rate of the microphone,
and the effect is marked once the filter takes it. When the filter refuses it, the app
runs it through voz.dll for the game and marks it, or refuses and the voice goes to the
game with no effect. With no ring, the app runs it through voz.dll for the
headphones and marks it at once, or refuses with no voz.dll. An unknown id refuses, and
so does an effect that does not fit the rate. Not saved: the app starts with no effect.
See the effect of POST /api/settings in `server.py:2229-2235` of `v0.7.0` and
`engine.py:1696-1712` of `v0.7.0`.
"""

from dataclasses import dataclass, replace

from ritmelli.audio.effects import SendVoicePreset
from ritmelli.features.voice.ops.effects import effects
from ritmelli.features.voice.ops.preset import DoesNotFit
from ritmelli.features.voice.ops.preset_of import preset_of
from ritmelli.features.voice.state import VoiceState
from ritmelli.kernel import Command, Outcome, Rejected, Result, Role, State, command


@command(roles={Role.PC, Role.PHONE}, example={"id": "none"})
@dataclass(frozen=True)
class VoiceEffect(Command):
    """id is the id of an effect in the effects of the voice slice,
    and none is no effect."""

    id: str

    def apply(self, state: State, /) -> Outcome[Result]:
        voice = state[VoiceState]
        if self.id not in ("none", *(each.id for each in effects())):
            return Outcome(state, rejected=Rejected("voice.no_effect", name=self.id))
        try:
            data = preset_of(self.id, voice.rate)
        except DoesNotFit:
            refused = Rejected("voice.does_not_fit", name=self.id)
            return Outcome(state, rejected=refused)
        sent = SendVoicePreset(data, preset_of(self.id, 48000), lane="voice.preset")
        return Outcome(state.put(replace(voice, asked=self.id)), reply_on=sent)
