import json

from ritmelli.audio.effects import SendTestTone
from ritmelli.features.session.play_test_tone import PlayTestTone
from ritmelli.features.voice.state import VoiceState
from ritmelli.kernel import Outcome, Rejected, State
from ritmelli.testing import run


def test_the_example_sends_the_beep_and_changes_nothing() -> None:
    example = PlayTestTone(**json.loads(json.dumps(PlayTestTone.EXAMPLE)))
    assert run(VoiceState(), example) == Outcome(
        State().put(VoiceState()),
        effects=(SendTestTone(),),
    )


def test_with_the_voice_muted_it_refuses_and_sends_no_beep() -> None:
    muted = State().put(VoiceState(muted=True))
    assert run(muted, PlayTestTone()) == Outcome(
        muted, rejected=Rejected("session.voice_muted")
    )
