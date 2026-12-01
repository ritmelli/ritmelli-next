import struct

from ritmelli.features.voice.ops.effects import effects
from ritmelli.features.voice.ops.preset import preset


def test_the_effects_load_each_with_its_own_order_and_a_name_in_pt_and_en() -> None:
    loaded = effects()
    assert len({each.order for each in loaded}) == len(loaded)
    assert all(each.name_pt and each.name_en for each in loaded)


def test_each_effect_writes_its_preset_at_48000_and_44100_hz() -> None:
    for each in effects():
        for rate in (48000.0, 44100.0):
            assert preset(each, rate)[8:16] == struct.pack("<d", rate), each.id
