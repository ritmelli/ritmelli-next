import runpy
import sys
from pathlib import Path

import beat_golden
import numpy as np
import pytest

from ritmelli.audio.beat import golden_test

BATIDA = """
from collections import namedtuple
Grade = namedtuple("Grade", "bpm periodo fase firme motivo")
def mark(*args):
    return len(args)
ataques = _grave_percussivo = _autocorr = _juizes = _lenta = mark
_concorda = _suave = _notas = _pente = _caixa = mark
def medir(x, sr):
    return Grade(len(x) / sr, 0.5, 0.25, True, "firm")
def fase(x, sr, periodo, perto):
    return periodo + sr, perto
"""


def test_run_on_a_copy_of_v0_7_0_it_writes_what_each_function_returns_by_key(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    (tmp_path / "batida.py").write_text(BATIDA, "utf-8")
    monkeypatch.setattr(golden_test, "GOLDEN", tmp_path / "golden.npz")
    monkeypatch.setattr(sys, "argv", ["beat_golden.py", str(tmp_path)])
    path = [*sys.path]
    try:
        runpy.run_path(beat_golden.__file__, run_name="__main__")
    finally:
        sys.path[:] = path
        sys.modules.pop("batida", None)
    calls = [*golden_test.onset_calls(), *golden_test.period_calls()]
    expected: dict[str, object] = {key: len(args) for key, _, args in calls}
    for name in golden_test.signals():
        expected[f"{name}/measure"] = [20.0, 0.5, 0.25, 1.0]
        expected[f"{name}/measure_reason"] = "firm"
        expected[f"{name}/phase"] = [48000.5, 0.25]
    with np.load(golden_test.GOLDEN) as written:
        assert {key: written[key].tolist() for key in written.files} == expected
