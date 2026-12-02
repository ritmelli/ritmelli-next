from ritmelli.audio.effects import SendVoicePreset, VoicePresetTaken
from ritmelli.features.voice.on_voice_preset_taken import voice_preset_taken
from ritmelli.features.voice.state import VoiceState
from ritmelli.kernel import Outcome, Rejected, State, message

SENT = SendVoicePreset(b"preset", lane="voice.preset")


def test_the_filter_takes_the_preset_and_the_effect_asked_is_marked() -> None:
    asked = State().put(VoiceState(effect="robo", asked="eco"))
    taken = voice_preset_taken(asked, VoicePresetTaken(SENT, 0))
    assert taken == Outcome(State().put(VoiceState(effect="eco")))


def test_the_filter_refuses_the_preset_so_the_voice_goes_with_no_effect() -> None:
    asked = State().put(VoiceState(effect="robo", asked="eco"))
    refused = voice_preset_taken(asked, VoicePresetTaken(SENT, 1))
    assert refused == Outcome(
        State().put(VoiceState(effect="none")), rejected=Rejected("voice.refused")
    )
    assert message(voice_preset_taken.__module__, "voice.refused").text == (
        "Couldn't turn on the voice effect. Your voice goes to the game with no effect."
    )


def test_with_nothing_asked_an_answer_of_the_filter_changes_nothing() -> None:
    marked = State().put(VoiceState(effect="eco"))
    assert voice_preset_taken(marked, VoicePresetTaken(SENT, 0)) == Outcome(marked)
