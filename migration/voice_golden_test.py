import pytest
import voice_golden

from ritmelli.features.voice.ops.effects import effects
from ritmelli.features.voice.ops.preset import preset
from ritmelli.features.voice.ops.preset_test import numbers


def test_each_effect_writes_the_preset_of_v0_7_0_at_each_rate() -> None:
    folder, rates = voice_golden.FOLDER, voice_golden.RATES
    names = {f"{each.id}-{rate}.bin" for each in effects() for rate in rates}
    assert {path.name for path in folder.iterdir()} == names
    for each in effects():
        for rate in rates:
            old = numbers((folder / f"{each.id}-{rate}.bin").read_bytes())
            new = numbers(preset(each, rate))
            assert new == pytest.approx(old, abs=1e-9), (each.id, rate)
