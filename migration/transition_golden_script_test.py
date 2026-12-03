import base64
import json
import runpy
import sys
import zlib
from pathlib import Path

import numpy as np
import pytest
import transition_golden
from numpy.testing import assert_equal

from ritmelli.audio.transition import golden_test

LEVELS = [[0.0, 480, 0.5], [0.01, 480, 0.25]]
RETURNED = [2.5, np.nan]
OLD = (
    "medir_fim medir_inicio escolha virada razao intro_baixa entrada_dj nivel_trecho"
    " medir_corpo batida_do_fim na_grade troca_grave velocidade_saida rampa_saida"
    " phase_excerpt_start"
).split()


def packed(values: list[float], dtype: type[np.generic]) -> str:
    return base64.b64encode(zlib.compress(np.array(values, dtype).tobytes())).decode()


def planted(old: Path, calls: list[dict[str, object]]) -> None:
    starts, frames, rms = zip(*LEVELS, strict=True)
    columns = {
        "t": packed([*starts], np.float64),
        "q": packed([*frames], np.int64),
        "r": packed([*rms], np.float32),
    }
    level = {"a": {"t": "t", "q": "q", "r32": "r"}}
    recorded = {"colunas": columns, "niveis": level, "casos": calls}
    (old / "dev").mkdir(parents=True)
    (old / "dev" / "testa_transicao.json").write_text(json.dumps(recorded), "utf-8")


def call(function: str, *args: object, **kw: object) -> dict[str, object]:
    return {"fn": function, "args": [*args], "kw": kw, "saida": [2.5, None]}


def test_main_writes_each_call_of_v0_7_0_under_the_english_name_of_its_function(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    starts = {"z": packed([0.5, 1.5], np.float64), "nd": "float64"}
    calls = [call(each, float(slot)) for slot, each in enumerate(OLD)]
    calls += [call("medir_fim", {"niv": "a"}), call("virada", starts)]
    planted(tmp_path, [*calls, call("troca_grave", 1.0, sr=1)])
    monkeypatch.setattr(transition_golden, "GOLDEN", tmp_path / "golden.npz")
    transition_golden.main(tmp_path)
    with np.load(tmp_path / "golden.npz") as golden:
        written = {key: golden[key] for key in golden.files}
    names = [*golden_test.PORTED, *golden_test.PENDING, *golden_test.LEFT_OUT]
    once = {f"{name}/0/0": float(slot) for slot, name in enumerate(names)}
    twice = {"ending/1/0": "levels/a", "handover/1/0": [0.5, 1.5]}
    keyword = {"bass_swap/1/0": 1.0, "bass_swap/1/sr": 1.0}
    called = {**once, **twice, **keyword}
    returned = {f"{key.rsplit('/', 1)[0]}/returned": RETURNED for key in called}
    assert_equal(written, {"levels/a": LEVELS, **called, **returned})


def test_run_as_a_script_it_writes_the_golden_file_next_to_the_transition_math(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    written: list[tuple[Path, list[str]]] = []

    def spy(path: Path, **arrays: object) -> None:
        written.append((path, sorted(arrays)))

    planted(tmp_path, [call("escolha", 1.5)])
    monkeypatch.setattr(np, "savez_compressed", spy)
    monkeypatch.setattr(sys, "argv", ["transition_golden.py", str(tmp_path)])
    runpy.run_path(transition_golden.__file__, run_name="__main__")
    golden = Path(__file__).parents[1] / "src/ritmelli/audio/transition/golden.npz"
    assert written == [(golden, ["choice/0/0", "choice/0/returned", "levels/a"])]
