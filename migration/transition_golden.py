import base64
import json
import sys
import zlib
from collections import Counter
from pathlib import Path
from typing import Any

import numpy as np
from numpy.typing import NDArray

GOLDEN = Path(__file__).parents[1] / "src/ritmelli/audio/transition/golden.npz"
NAMES = {
    "medir_fim": "ending",
    "medir_inicio": "beginning",
    "escolha": "choice",
    "virada": "handover",
    "razao": "ratio",
    "intro_baixa": "low_intro",
    "entrada_dj": "dj_entry",
    "nivel_trecho": "level",
    "medir_corpo": "body",
    "batida_do_fim": "last_beat",
    "na_grade": "on_grid",
    "troca_grave": "bass_swap",
    "velocidade_saida": "velocity_out",
    "rampa_saida": "ramp_out",
    "phase_excerpt_start": "phase_excerpt_start",
}


def unpacked(text: str, dtype: str | type[np.generic]) -> NDArray[Any]:
    return np.frombuffer(zlib.decompress(base64.b64decode(text)), dtype=dtype)


def table(level: Any, columns: Any) -> NDArray[Any]:
    starts = unpacked(columns[level["t"]], np.float64)
    frames = unpacked(columns[level["q"]], np.int64)
    return np.column_stack(
        (starts, frames, unpacked(columns[level["r32"]], np.float32))
    )


def array(value: Any) -> NDArray[Any]:
    match value:
        case {"niv": str() as key}:
            return np.array(f"levels/{key}")
        case {"z": str() as text, "nd": str() as dtype}:
            return unpacked(text, dtype)
        case _:
            return np.array(value, dtype=np.float64)


def main(old: Path, /) -> None:
    recorded = json.loads((old / "dev" / "testa_transicao.json").read_bytes())
    arrays: dict[str, Any] = {
        f"levels/{key}": table(level, recorded["colunas"])
        for key, level in recorded["niveis"].items()
    }
    seen = Counter[str]()
    for call in recorded["casos"]:
        name = NAMES[call["fn"]]
        prefix = f"{name}/{seen[name]}"
        seen[name] += 1
        for slot, value in [*enumerate(call["args"]), *call["kw"].items()]:
            arrays[f"{prefix}/{slot}"] = array(value)
        arrays[f"{prefix}/returned"] = array(call["saida"])
    np.savez_compressed(GOLDEN, **arrays)


if __name__ == "__main__":
    main(Path(sys.argv[1]))
