from dataclasses import replace

from ritmelli.audio.effects import SendVoicePreset, VoiceByAppFailed
from ritmelli.features.voice.state import VoiceState
from ritmelli.kernel import Outcome, Result, State, on


@on(VoiceByAppFailed)
def voice_by_app_failed(state: State, _event: VoiceByAppFailed, /) -> Outcome[Result]:
    voice = state[VoiceState]
    if voice.asked is not None:
        return Outcome(state)
    off = replace(voice, effect="none", asked="none")
    sent = SendVoicePreset(b"", b"", lane="voice.preset")
    return Outcome(state.put(off), effects=(sent,))
