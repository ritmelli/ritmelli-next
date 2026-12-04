from ritmelli.audio.effects import SendVoicePreset, VoiceByAppFailed
from ritmelli.features.voice.on_voice_by_app_failed import voice_by_app_failed
from ritmelli.features.voice.state import VoiceState
from ritmelli.kernel import Outcome, State


def test_the_effect_goes_back_to_none_unless_a_newer_one_is_asked() -> None:
    on = State().put(VoiceState(effect="eco"))
    newer = State().put(VoiceState(effect="eco", asked="robo"))
    assert voice_by_app_failed(on, VoiceByAppFailed()) == Outcome(
        State().put(VoiceState(asked="none")),
        effects=(SendVoicePreset(b"", b"", lane="voice.preset"),),
    )
    assert voice_by_app_failed(newer, VoiceByAppFailed()) == Outcome(newer)
