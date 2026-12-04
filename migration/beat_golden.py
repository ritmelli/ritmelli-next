import importlib
import sys
from pathlib import Path
from types import ModuleType
from typing import Any

import numpy as np

from ritmelli.audio.beat import golden_test
from ritmelli.audio.messages import RATE

OLD = {
    "onsets": "ataques",
    "percussive_bass": "_grave_percussivo",
    "autocorrelation": "_autocorr",
    "guesses": "_juizes",
    "slow_octave": "_lenta",
    "agrees": "_concorda",
    "smooth": "_suave",
    "scores": "_notas",
    "comb": "_pente",
    "snare": "_caixa",
}


def recorded(old: ModuleType) -> dict[str, Any]:
    calls = [*golden_test.onset_calls(), *golden_test.period_calls()]
    found = {
        key: np.asarray(getattr(old, OLD[function.__name__])(*args))
        for key, function, args in calls
    }
    for name, x in golden_test.signals().items():
        grid = old.medir(x, RATE)
        found[f"{name}/measure"] = np.asarray(grid[:4])
        found[f"{name}/measure_reason"] = np.asarray(grid.motivo)
        found[f"{name}/phase"] = np.asarray(old.fase(x, RATE, grid.periodo, grid.fase))
    return found


def main(old: Path, /) -> None:
    sys.path.append(str(old))
    batida = importlib.import_module("batida")
    np.savez_compressed(golden_test.GOLDEN, **recorded(batida))


if __name__ == "__main__":
    main(Path(sys.argv[1]))
