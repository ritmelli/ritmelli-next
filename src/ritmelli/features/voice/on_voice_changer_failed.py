from dataclasses import replace

from ritmelli.features.voice.ops.pedal import switched
from ritmelli.features.voice.state import Pedal, VoiceState
from ritmelli.kernel import Outcome, Result, State, message, on
from ritmelli.ports.voice_changer.effects import VoiceChangerFailed


@on(VoiceChangerFailed)
def voice_changer_failed(state: State, event: VoiceChangerFailed, /) -> Outcome[Result]:
    voice = state[VoiceState]
    if switched(voice, "none"):
        voice = replace(voice, effect="none", asked=None)
    match voice.pedal:
        case Pedal() as pedal:
            said = message(__name__, f"voice.changer.{event.reason}")
            off = replace(pedal, step=None, progress=None, error=said)
            voice = replace(voice, pedal=off)
        case None:
            pass
    return Outcome(state.put(voice))
