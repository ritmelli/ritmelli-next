"""Choose the voice of the voice changer pedal, with a reply at once. With no pedal, or
with a voice the pedal does not have, it refuses. Another voice is saved, and the voice
already chosen measures the speaker pitch again. With the pedal on, the voice changer
stops and starts again with the chosen voice.
See the POST /api/pedal_voz in `server.py:2295-2307` of `v0.7.0`.
"""

from dataclasses import dataclass, replace

from ritmelli.features.voice.ops.pedal import LANE, started, switched
from ritmelli.features.voice.state import VoiceState
from ritmelli.kernel import Command, Outcome, Rejected, Result, Role, State, command
from ritmelli.ports.voice_changer.effects import StartVoiceChanger
from ritmelli.storage.effects import SaveSettings


@command(roles={Role.PC, Role.PHONE}, example={"voice": "deep"})
@dataclass(frozen=True)
class PedalVoice(Command):
    """voice is the id of one of the voices of the pedal."""

    voice: str

    def apply(self, state: State, /) -> Outcome[Result]:
        voice = state[VoiceState]
        if voice.pedal is None:
            return Outcome(state, rejected=Rejected("voice.no_pedal"))
        if self.voice not in voice.pedal.voices:
            refused = Rejected("voice.no_voice", name=self.voice)
            return Outcome(state, rejected=refused)
        if self.voice == (voice.pedal_voice or voice.pedal.voices[0]):
            chosen, saved = replace(voice, speaker_hz=None), ()
        else:
            chosen = replace(voice, pedal_voice=self.voice)
            saved = (SaveSettings("voice.pedal_voice", self.voice),)
        stop = switched(voice, "none")
        if not stop:
            return Outcome(state.put(chosen), effects=saved)
        start = StartVoiceChanger(self.voice, chosen.speaker_hz, lane=LANE)
        again = replace(chosen, pedal=started(voice.pedal, chosen.speaker_hz))
        return Outcome(state.put(again), effects=(*saved, *stop, start))
