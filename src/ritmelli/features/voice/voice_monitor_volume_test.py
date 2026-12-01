import json

import pytest

from ritmelli.audio.effects import SetVoiceMonitorGain
from ritmelli.features.voice.state import VoiceState
from ritmelli.features.voice.voice_monitor_volume import (
    VoiceMonitorVolume,
    VoiceMonitorVolumeSet,
)
from ritmelli.kernel import Outcome, State
from ritmelli.storage.effects import SaveSettings
from ritmelli.testing import run

SENT = VoiceMonitorVolume(**json.loads(json.dumps(VoiceMonitorVolume.EXAMPLE)))


@pytest.mark.parametrize(
    ("level", "kept"), [(SENT.level, 0.5), (2.0, 1.0), (-0.5, 0.0)]
)
def test_the_level_goes_to_the_headphones_and_is_saved_and_past_an_end_is_that_end(
    level: float, kept: float
) -> None:
    assert run(VoiceState(), VoiceMonitorVolume(level)) == Outcome(
        State().put(VoiceState(monitor_volume=kept)),
        effects=(
            SetVoiceMonitorGain(kept),
            SaveSettings("voice.monitor_volume", kept),
        ),
        result=VoiceMonitorVolumeSet(kept),
    )
