from dataclasses import replace

from ritmelli.features.voice.state import Pedal, VoiceState
from ritmelli.kernel import Outcome, Result, State, on
from ritmelli.ports.voice_changer.effects import VoiceChangerListening

TWELFTHS = 12


@on(VoiceChangerListening)
def voice_changer_listening(
    state: State, event: VoiceChangerListening, /
) -> Outcome[Result]:
    heard = max(0.0, min(1.0, event.progress))
    progress = round(round(heard * TWELFTHS) / TWELFTHS, 3)
    voice = state[VoiceState]
    match voice.pedal:
        case Pedal() as pedal:
            listening = replace(pedal, step="listening", progress=progress)
            voice = replace(voice, pedal=listening)
        case None:
            pass
    return Outcome(state.put(voice))
