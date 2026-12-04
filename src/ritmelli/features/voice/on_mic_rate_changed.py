from dataclasses import replace

from ritmelli.audio.effects import MicRateChanged, SendVoicePreset
from ritmelli.features.voice.ops.preset import DoesNotFit
from ritmelli.features.voice.ops.preset_of import preset_of
from ritmelli.features.voice.state import VoiceState
from ritmelli.kernel import Outcome, Result, State, on


@on(MicRateChanged)
def mic_rate_changed(state: State, event: MicRateChanged, /) -> Outcome[Result]:
    voice = replace(state[VoiceState], rate=event.hz)
    if voice.asked is None and voice.effect == "none":
        return Outcome(state.put(voice))
    chosen = voice.effect if voice.asked is None else voice.asked
    try:
        data = preset_of(chosen, voice.rate)
    except DoesNotFit:
        chosen, data = "none", b""
    sent = SendVoicePreset(data, preset_of(chosen, 48000), lane="voice.preset")
    return Outcome(state.put(replace(voice, asked=chosen)), effects=(sent,))
