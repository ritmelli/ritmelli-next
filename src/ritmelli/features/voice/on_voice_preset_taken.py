from dataclasses import replace

from ritmelli.audio.effects import VoicePresetTaken
from ritmelli.features.voice.state import VoiceState
from ritmelli.kernel import Outcome, Rejected, Result, State, on


@on(VoicePresetTaken)
def voice_preset_taken(state: State, event: VoicePresetTaken, /) -> Outcome[Result]:
    voice = state[VoiceState]
    if voice.asked is None:
        return Outcome(state)
    if event.error == 0:
        return Outcome(state.put(replace(voice, effect=voice.asked, asked=None)))
    raw = state.put(replace(voice, effect="none", asked=None))
    return Outcome(raw, rejected=Rejected("voice.refused"))
