from typing import Literal

from ritmelli.audio.effects import SendVoicePreset, VoicePresetTaken
from ritmelli.features.voice.on_voice_changer_failed import voice_changer_failed
from ritmelli.features.voice.on_voice_preset_taken import voice_preset_taken
from ritmelli.features.voice.state import Pedal, VoiceState
from ritmelli.kernel import Message, Outcome, State
from ritmelli.ports.voice_changer.effects import (
    ChildReason,
    StartVoiceChanger,
    VoiceChangerFailed,
)

VOICES = ("deep", "high")
START = StartVoiceChanger("deep", None, lane="voice.changer")
LISTENING = Pedal(VOICES, "listening", 0.5)
NO_EFFECT = " Your voice goes to the game with no effect."
SAID: dict[ChildReason | Literal["ended"], Message] = {
    "filter": Message(
        "voice.changer.filter",
        {},
        "The voice changer needs Ritmelli's filter on the microphone, and this"
        f" microphone doesn't have it.{NO_EFFECT}",
    ),
    "voice": Message(
        "voice.changer.voice",
        {},
        "The files of the chosen voice are missing or damaged. Reinstall Ritmelli."
        f"{NO_EFFECT}",
    ),
    "engine": Message(
        "voice.changer.engine",
        {},
        f"Couldn't load the models of the voice changer. Reinstall Ritmelli.{NO_EFFECT}",
    ),
    "card": Message(
        "voice.changer.card",
        {},
        f"The voice changer couldn't run on the graphics card.{NO_EFFECT}",
    ),
    "convert": Message(
        "voice.changer.convert",
        {},
        f"The voice changer stopped converting the voice.{NO_EFFECT}",
    ),
    "ended": Message(
        "voice.changer.ended",
        {},
        f"The voice changer closed unexpectedly.{NO_EFFECT}",
    ),
}
FAILED = VoiceChangerFailed(START, "card")


def test_each_reason_shows_its_text_on_the_pedal_and_the_effect_goes_back_to_none() -> (
    None
):
    on = State().put(VoiceState(effect="voice-changer", pedal=LISTENING))
    failed = {
        reason: voice_changer_failed(on, VoiceChangerFailed(START, reason))
        for reason in SAID
    }
    assert failed == {
        reason: Outcome(State().put(VoiceState(pedal=Pedal(VOICES, error=said))))
        for reason, said in SAID.items()
    }


def test_the_pedal_ends_off_whether_the_failure_or_the_answer_of_its_preset_comes_first() -> (
    None
):
    asked = State().put(
        VoiceState(effect="eco", asked="voice-changer", pedal=LISTENING)
    )
    answer = VoicePresetTaken(SendVoicePreset(b"", b"", lane="voice.preset"), 0, "none")
    answered_first = voice_changer_failed(
        voice_preset_taken(asked, answer).state, FAILED
    )
    failed_first = voice_preset_taken(voice_changer_failed(asked, FAILED).state, answer)
    off = State().put(VoiceState(pedal=Pedal(VOICES, error=SAID["card"])))
    assert (answered_first, failed_first) == (Outcome(off), Outcome(off))


def test_with_another_effect_in_force_a_failure_leaves_it_and_the_effect_asked() -> (
    None
):
    other = State().put(VoiceState(effect="robo", asked="eco", pedal=LISTENING))
    assert voice_changer_failed(other, FAILED) == Outcome(
        State().put(
            VoiceState(
                effect="robo", asked="eco", pedal=Pedal(VOICES, error=SAID["card"])
            )
        )
    )
