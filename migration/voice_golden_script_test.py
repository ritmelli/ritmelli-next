import runpy
import sys
from collections.abc import Iterator
from pathlib import Path

import pytest
import voice_golden

from ritmelli.features.voice.ops.effects import effects


@pytest.fixture
def old(tmp_path: Path) -> Iterator[Path]:
    path = [*sys.path]
    yield tmp_path / "old"
    sys.path[:] = path
    for name in ("microfone.preset", "microfone"):
        sys.modules.pop(name, None)


def _planted(old: Path, returned: str) -> None:
    (old / "microfone").mkdir(parents=True)
    preset = f"def preset(effect, rate):\n    return {returned}\n"
    (old / "microfone" / "preset.py").write_text(preset, "utf-8")


def test_main_writes_each_effect_at_each_rate_with_the_bytes_of_its_preset(
    old: Path, tmp_path: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    _planted(old, 'f"{effect} {rate}".encode()')
    monkeypatch.setattr(voice_golden, "FOLDER", tmp_path / "golden")
    voice_golden.main(old)
    written = {each.name: each.read_bytes() for each in (tmp_path / "golden").iterdir()}
    assert written == {
        f"{each.id}-{rate}.bin": f"{each.id} {rate}".encode()
        for each in effects()
        for rate in (48000, 44100)
    }


def test_a_preset_v0_7_0_does_not_give_stops_with_its_id_and_rate(
    tmp_path: Path,
) -> None:
    def preset(effect: str, rate: int) -> bytes | None:
        return None if (effect, rate) == ("eco", 44100) else b"kept"

    with pytest.raises(SystemExit, match="no preset for eco at 44100 Hz"):
        voice_golden.golden(preset, ["robo", "eco"], (48000, 44100), tmp_path)
    kept = ["eco-48000.bin", "robo-44100.bin", "robo-48000.bin"]
    assert sorted(each.name for each in tmp_path.iterdir()) == kept


def test_run_as_a_script_it_takes_the_clone_of_v0_7_0_given(
    old: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    _planted(old, "None")
    monkeypatch.setattr(sys, "argv", ["voice_golden.py", str(old)])
    with pytest.raises(SystemExit, match=r"no preset for .+ at 48000 Hz"):
        runpy.run_path(voice_golden.__file__, run_name="__main__")
