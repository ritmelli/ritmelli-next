import ctypes
import shutil
import sys
from pathlib import Path
from types import SimpleNamespace

import numpy as np
import pytest
from numpy.typing import NDArray

from ritmelli.audio.messages import BLOCK, RATE
from ritmelli.features.voice.ops.effects import effects
from ritmelli.features.voice.ops.preset_of import preset_of
from ritmelli.ports.voice_dll.run import Chain, VoiceDll, voice_dll

pytestmark = pytest.mark.skipif(sys.platform != "win32", reason="a Windows DLL")

INVALID_PRESET = 1
RATE_DIFFERS = 3
BUILT = Path(__file__).parents[4] / "filter" / "apo" / "saida" / "voz.dll"


def loaded() -> VoiceDll:
    dll = voice_dll()
    assert dll is not None
    return dll


def chain(effect_id: str) -> Chain:
    made = loaded().chain(preset_of(effect_id, RATE), RATE)
    assert isinstance(made, Chain)
    return made


def sine() -> NDArray[np.float32]:
    seconds = np.arange(BLOCK) / RATE
    return (0.5 * np.sin(2 * np.pi * 220 * seconds)).astype(np.float32)


@pytest.mark.timeout(5)
def test_each_effect_at_48_khz_makes_a_chain_that_gives_a_finite_block() -> None:
    finite: dict[str, bool] = {}
    for each in effects():
        made, block = chain(each.id), sine()
        finite[each.id] = made.process(block) and bool(np.isfinite(block).all())
        made.close()
    assert finite == {each.id: True for each in effects()}


def test_random_bytes_are_refused_as_an_invalid_preset() -> None:
    noise = np.random.default_rng(7).bytes(4096)
    assert loaded().chain(noise, RATE) == INVALID_PRESET


def test_a_preset_of_44_1_khz_makes_a_chain_of_44_1_khz_and_not_one_of_48_khz() -> None:
    preset = preset_of("eco", 44100)
    made = loaded().chain(preset, 44100)
    assert isinstance(made, Chain)
    made.close()
    assert loaded().chain(preset, RATE) == RATE_DIFFERS


def test_a_chain_closed_twice_is_freed_once(monkeypatch: pytest.MonkeyPatch) -> None:
    real, freed = ctypes.WinDLL(str(BUILT)), list[int | None]()

    def destroy(handle: ctypes.c_void_p) -> None:
        freed.append(handle.value)
        real.voz_destroi(handle)

    spied = SimpleNamespace(
        voz_cria=real.voz_cria, voz_processa=real.voz_processa, voz_destroi=destroy
    )

    def opened(name: str) -> SimpleNamespace:
        return spied

    monkeypatch.setattr(ctypes, "WinDLL", opened)
    made = chain("eco")
    made.close()
    made.close()
    assert [each is not None for each in freed] == [True, False]


def test_the_dll_is_found_where_compila_bat_leaves_it_and_where_the_exe_ships_it(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    loaded()
    monkeypatch.setattr(sys, "frozen", True, raising=False)
    monkeypatch.setattr(sys, "executable", str(tmp_path / "ritmelli.exe"))
    assert voice_dll() is None
    shipped = tmp_path / "_internal" / "microfone"
    shipped.mkdir(parents=True)
    shutil.copyfile(BUILT, shipped / "voz.dll")
    assert voice_dll() is not None


def test_a_block_of_nan_gives_false() -> None:
    made = chain("eco")
    assert made.process(np.full(BLOCK, np.nan, np.float32)) is False
    made.close()
