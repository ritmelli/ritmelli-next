import json

import pytest

from ritmelli.features.voice.mic_volume import MicVolume
from ritmelli.features.voice.state import VoiceState
from ritmelli.kernel import Outcome, State
from ritmelli.ports.win_volume.effects import SetMicVolume
from ritmelli.testing import run

SENT = MicVolume(**json.loads(json.dumps(MicVolume.EXAMPLE)))


@pytest.mark.parametrize(
    ("level", "kept"), [(SENT.level, 0.5), (2.0, 1.0), (-0.5, 0.0)]
)
def test_the_level_goes_to_windows_and_shows_at_once_and_past_an_end_is_that_end(
    level: float, kept: float
) -> None:
    assert run(VoiceState(muted=True), MicVolume(level)) == Outcome(
        State().put(VoiceState(mic_volume=kept, muted=True)),
        effects=(SetMicVolume(kept),),
    )
