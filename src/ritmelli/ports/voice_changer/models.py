import json
from collections.abc import Callable, Mapping
from pathlib import Path

import numpy as np
from numpy.typing import NDArray

from ritmelli.audio.voice_changer.converter import (
    DECODED,
    HEARD,
    WINDOW,
    Model,
    Models,
    Reference,
)
from ritmelli.audio.voice_changer.f0 import Mel, MelSettings
from ritmelli.audio.voice_changer.resample import Resampler


def _found(folder: Path, suffix: str) -> Path:
    named = list(folder.glob(f"*{suffix}"))
    if len(named) != 1:
        raise FileNotFoundError(f"{folder}: expected one *{suffix}, found {len(named)}")
    return named[0]


def _resampler(kernel: NDArray[np.float32], meta: Mapping[str, int]) -> Resampler:
    return Resampler(kernel, meta["de"], meta["para"], meta["largura"])


def _reference(voice_engine: Path) -> Reference:
    meta = json.loads((voice_engine / "meta.json").read_bytes())
    mel_settings = meta["mel"]
    with np.load(voice_engine / "ref.npz") as arrays:
        return Reference(
            Mel(
                MelSettings(
                    mel_settings["n_fft"], mel_settings["salto"], mel_settings["piso"]
                ),
                arrays["mel_janela"],
                arrays["mel_base"],
            ),
            arrays["centavos"],
            _resampler(arrays["re_in_nucleo"], meta["re_in"]),
            _resampler(arrays["re_out_nucleo"], meta["re_out"]),
            meta["sr_modelo"],
            meta["amostras_por_quadro"],
        )


def load(
    voice_engine: Path, voice: Path, open_model: Callable[[Path, bool], Model]
) -> tuple[Reference, Models]:
    return _reference(voice_engine), Models(
        open_model(_found(voice_engine, f"contentvec_n{HEARD}_fp16.onnx"), False),
        open_model(_found(voice_engine, "fcpe_fp16.onnx"), False),
        open_model(_found(voice, f"_encp_q{WINDOW}_fp16.onnx"), True),
        open_model(_found(voice, f"_dec_q{DECODED}_fp16.onnx"), True),
    )
