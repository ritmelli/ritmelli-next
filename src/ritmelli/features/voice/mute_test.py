import json

from ritmelli.audio.effects import MuteVoice
from ritmelli.features.voice.mute import Mute
from ritmelli.features.voice.state import VoiceState
from ritmelli.kernel import Outcome, State
from ritmelli.testing import run


def test_the_example_mutes_the_voice_for_the_game_and_saves_nothing() -> None:
    example = Mute(**json.loads(json.dumps(Mute.EXAMPLE)))
    assert run(VoiceState(), example) == Outcome(
        State().put(VoiceState(muted=True)),
        effects=(MuteVoice(True),),
    )
