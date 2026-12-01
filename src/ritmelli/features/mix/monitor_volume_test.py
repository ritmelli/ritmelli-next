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
    assert [run(MixState(), MonitorVolume(level)) for level in (1.5, -0.5)] == [
        Outcome(
            State().put(MixState(monitor_volume=end)),
            effects=(SetMonitorGain(end), SaveSettings("mix.monitor_volume", end)),
            result=MonitorVolumeSet(end),
        )
        for end in (1.0, 0.0)
    ]
