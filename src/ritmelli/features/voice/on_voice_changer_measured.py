from dataclasses import replace

from ritmelli.features.voice.state import Pedal, VoiceState
from ritmelli.features.voice.tuning import READY_S
from ritmelli.kernel import Outcome, Result, State, on
from ritmelli.ports.clock.effects import Wait
from ritmelli.ports.voice_changer.effects import VoiceChangerMeasured
from ritmelli.storage.effects import SaveSettings


@on(VoiceChangerMeasured)
def voice_changer_measured(
    state: State, event: VoiceChangerMeasured, /
) -> Outcome[Result]:
    hz = round(event.hz, 1)
    voice = replace(state[VoiceState], speaker_hz=hz)
    match voice.pedal:
        case Pedal() as pedal:
            voice = replace(voice, pedal=replace(pedal, step="ready", progress=None))
        case None:
            pass
    saved = SaveSettings("voice.speaker_hz", hz)
    ready = Wait(READY_S, lane="voice.ready")
    return Outcome(state.put(voice), effects=(saved, ready))
