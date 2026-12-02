import struct

import pytest
import voice_golden

from ritmelli.features.voice.ops.effects import effects
from ritmelli.features.voice.ops.preset import HEADER, preset

STAGE = struct.Struct("<II")


def _read(written: bytes) -> tuple[list[object], list[float]]:
    magic, version, rate, gain, leveled, stages, extra, generator, *leveler = (
        HEADER.unpack_from(written)
    )
    shape: list[object] = [
        len(written),
        magic,
        version,
        rate,
        leveled,
        stages,
        extra,
        generator,
    ]
    numbers: list[float] = [gain, *leveler]
    at = HEADER.size
    while at < len(written):
        kind, count = STAGE.unpack_from(written, at)
        shape.append((kind, count))
        numbers += struct.unpack_from(f"<{count}d", written, at + STAGE.size)
        at += STAGE.size + 8 * count
    return shape, numbers


def test_each_effect_writes_the_preset_of_v0_7_0_at_each_rate() -> None:
    folder, rates = voice_golden.FOLDER, voice_golden.RATES
    names = {f"{each.id}-{rate}.bin" for each in effects() for rate in rates}
    assert {path.name for path in folder.iterdir()} == names
    for each in effects():
        for rate in rates:
            shape, numbers = _read(preset(each, rate))
            old = _read((folder / f"{each.id}-{rate}.bin").read_bytes())
            assert shape == old[0], (each.id, rate)
            assert numbers == pytest.approx(old[1], abs=1e-9), (each.id, rate)
