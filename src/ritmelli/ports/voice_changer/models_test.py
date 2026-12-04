import json
import re
from collections.abc import Mapping
from pathlib import Path
from typing import Any, NamedTuple

import numpy as np
import pytest
from numpy.typing import NDArray

from ritmelli.audio.voice_changer.f0 import Mel, MelSettings
from ritmelli.audio.voice_changer.resample import Resampler
from ritmelli.ports.voice_changer.models import load

CONTENT = "contentvec_n22080_fp16.onnx"
F0 = "fcpe_fp16.onnx"
ENCODER = "deep_encp_q334_fp16.onnx"
DECODER = "deep_dec_q32_fp16.onnx"
MEL_WINDOW = np.hanning(16).astype(np.float32)
MEL_BASE = np.linspace(0, 1, 27, dtype=np.float32).reshape(3, 9)
CENTS = np.arange(5, dtype=np.float32) * 20
KERNEL_TO_16K = np.linspace(-1, 1, 9, dtype=np.float32).reshape(1, 1, 9)
KERNEL_TO_48K = np.linspace(1, 2, 15, dtype=np.float32).reshape(3, 1, 5)


class Opened(NamedTuple):
    path: Path
    fixed: bool
    inputs: tuple[str, ...] = ()

    def run(self, inputs: Mapping[str, NDArray[Any]]) -> list[NDArray[Any]]:
        return []


def written(
    tmp_path: Path, engine_models: tuple[str, ...], voice_models: tuple[str, ...]
) -> tuple[Path, Path]:
    engine, voice = tmp_path / "engine", tmp_path / "voice"
    for folder, names in ((engine, engine_models), (voice, voice_models)):
        folder.mkdir()
        for name in names:
            (folder / name).touch()
    meta = {
        "re_in": {"de": 48000, "para": 16000, "largura": 4},
        "re_out": {"de": 32000, "para": 48000, "largura": 2},
        "mel": {"n_fft": 16, "salto": 4, "piso": 0.5},
        "sr_modelo": 32000,
        "amostras_por_quadro": 320,
    }
    (engine / "meta.json").write_text(json.dumps(meta), "utf-8")
    np.savez(
        engine / "ref.npz",
        mel_janela=MEL_WINDOW,
        mel_base=MEL_BASE,
        centavos=CENTS,
        re_in_nucleo=KERNEL_TO_16K,
        re_out_nucleo=KERNEL_TO_48K,
    )
    return engine, voice


def test_the_four_models_open_each_found_by_its_suffix_and_fixed_or_not(
    tmp_path: Path,
) -> None:
    engine, voice = written(tmp_path, (CONTENT, F0), (ENCODER, DECODER))
    _, models = load(engine, voice, Opened)
    assert models == (
        Opened(engine / CONTENT, False),
        Opened(engine / F0, False),
        Opened(voice / ENCODER, True),
        Opened(voice / DECODER, True),
    )


def test_the_reference_holds_what_ref_npz_and_meta_json_say(tmp_path: Path) -> None:
    engine, voice = written(tmp_path, (CONTENT, F0), (ENCODER, DECODER))
    reference, _ = load(engine, voice, Opened)
    samples = np.random.default_rng(1).standard_normal(64).astype(np.float32)
    mel = Mel(MelSettings(16, 4, 0.5), MEL_WINDOW, MEL_BASE)
    assert np.array_equal(reference.mel(samples), mel(samples))
    assert np.array_equal(reference.cents, CENTS)
    to_16k = Resampler(KERNEL_TO_16K, 48000, 16000, 4)
    assert np.array_equal(reference.to_16k(samples), to_16k(samples))
    to_48k = Resampler(KERNEL_TO_48K, 32000, 48000, 2)
    assert np.array_equal(reference.to_48k(samples), to_48k(samples))
    assert (reference.model_rate, reference.model_block) == (32000, 320)


def test_two_models_with_one_suffix_are_refused_naming_their_folder(
    tmp_path: Path,
) -> None:
    other = "high_dec_q32_fp16.onnx"
    engine, voice = written(tmp_path, (CONTENT, F0), (ENCODER, DECODER, other))
    refused = rf"^{re.escape(str(voice))}: expected one \*_dec_q32_fp16\.onnx, found 2$"
    with pytest.raises(FileNotFoundError, match=refused):
        load(engine, voice, Opened)


def test_a_missing_model_is_refused_naming_its_folder(tmp_path: Path) -> None:
    engine, voice = written(tmp_path, (CONTENT,), (ENCODER, DECODER))
    refused = rf"^{re.escape(str(engine))}: expected one \*fcpe_fp16\.onnx, found 0$"
    with pytest.raises(FileNotFoundError, match=refused):
        load(engine, voice, Opened)
