import json

from ritmelli.audio.effects import SetMonitorGain
from ritmelli.features.mix.monitor_volume import MonitorVolume, MonitorVolumeSet
from ritmelli.features.mix.state import MixState
from ritmelli.kernel import Outcome, State
from ritmelli.storage.effects import SaveSettings
from ritmelli.testing import run


def test_the_example_goes_to_the_headphones_and_the_settings() -> None:
    example = MonitorVolume(**json.loads(json.dumps(MonitorVolume.EXAMPLE)))
    assert run(MixState(), example) == Outcome(
        State().put(MixState(monitor_volume=0.3)),
        effects=(SetMonitorGain(0.3), SaveSettings("mix.monitor_volume", 0.3)),
        result=MonitorVolumeSet(0.3),
    )


def test_a_level_past_either_end_is_that_end() -> None:
    ends = [run(MixState(), MonitorVolume(level)).result for level in (1.5, -0.5)]
    assert ends == [MonitorVolumeSet(1.0), MonitorVolumeSet(0.0)]
