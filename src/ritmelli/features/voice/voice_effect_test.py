import json

import pytest

from ritmelli.audio.effects import SendVoicePreset, VoicePresetTaken
from ritmelli.features.voice.on_voice_preset_taken import voice_preset_taken
from ritmelli.features.voice.ops.effect import effect
from ritmelli.features.voice.ops.effects import effects
from ritmelli.features.voice.ops.preset import preset
from ritmelli.features.voice.state import VoiceState
from ritmelli.features.voice.voice_effect import VoiceEffect
from ritmelli.kernel import Outcome, Rejected, State
from ritmelli.testing import run

SENT = VoiceEffect(**json.loads(json.dumps(VoiceEffect.EXAMPLE)))
ECHO = next(each for each in effects() if each.id == "eco")
UNFIT_AT_48000 = effect(
    """
    order = 3
    group = "radio"
    compensation_db = 0
    name = {pt = "Teste", en = "Test"}
    stage = [{kind = "butterworth_highpass", hz = 30000, order = 2}]
    """,
    "locutor",
)


def test_an_effect_sends_its_preset_at_the_rate_of_the_microphone() -> None:
    before = VoiceState(effect="robo", rate=44100)
    assert run(before, VoiceEffect("eco")) == Outcome(
        State().put(VoiceState(effect="robo", rate=44100, asked="eco")),
        reply_on=SendVoicePreset(preset(ECHO, 44100), lane="voice.preset"),
    )


def test_none_replaces_an_effect_asked_in_its_lane_and_its_answer_marks_none() -> None:
    first = run(VoiceState(effect="robo"), VoiceEffect("eco"))
    empty = SendVoicePreset(b"", lane="voice.preset")
    second = run(first.state, SENT)
    taken = voice_preset_taken(second.state, VoicePresetTaken(empty, 0))
    assert second == Outcome(
        State().put(VoiceState(effect="robo", asked="none")), reply_on=empty
    )
    assert taken == Outcome(State().put(VoiceState(effect="none")))


def test_an_unknown_id_or_an_effect_that_does_not_fit_the_rate_changes_nothing(
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    monkeypatch.setattr(
        "ritmelli.features.voice.ops.preset_of.effects", lambda: (UNFIT_AT_48000,)
    )
    before = State().put(VoiceState(effect="eco"))
    unknown = run(before, VoiceEffect("nope"))
    too_high = run(before, VoiceEffect("locutor"))
    assert unknown == Outcome(before, rejected=Rejected("voice.no_effect", name="nope"))
    assert too_high == Outcome(
        before, rejected=Rejected("voice.does_not_fit", name="locutor")
    )
