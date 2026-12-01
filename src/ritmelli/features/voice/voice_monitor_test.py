import json

from ritmelli.audio.effects import SetVoiceMonitor
from ritmelli.features.voice.state import VoiceState
from ritmelli.features.voice.voice_monitor import VoiceMonitor
from ritmelli.kernel import Outcome, State
from ritmelli.testing import run

SENT = VoiceMonitor(**json.loads(json.dumps(VoiceMonitor.EXAMPLE)))


def test_one_hears_the_own_voice_in_the_headphones_and_nothing_is_saved() -> None:
    assert run(VoiceState(), SENT) == Outcome(
        State().put(VoiceState(monitor=True)),
        effects=(SetVoiceMonitor(True),),
    )
