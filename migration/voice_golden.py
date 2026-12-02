import importlib
import sys
from collections.abc import Callable, Iterable
from pathlib import Path

FOLDER = Path(__file__).with_name("voice_golden")
EFFECTS = (
    Path(__file__).parents[1] / "src" / "ritmelli" / "features" / "voice" / "effects"
)
RATES = (48000, 44100)


def golden(
    preset: Callable[[str, int], bytes | None],
    ids: Iterable[str],
    rates: tuple[int, ...],
    folder: Path,
    /,
) -> None:
    folder.mkdir(exist_ok=True)
    for each in ids:
        for rate in rates:
            written = preset(each, rate)
            if written is None:
                raise SystemExit(f"v0.7.0 gave no preset for {each} at {rate} Hz")
            (folder / f"{each}-{rate}.bin").write_bytes(written)


def main(old: Path, /) -> None:
    sys.path.append(str(old))
    preset = importlib.import_module("microfone.preset").preset
    golden(preset, (each.stem for each in EFFECTS.glob("*.toml")), RATES, FOLDER)


if __name__ == "__main__":
    main(Path(sys.argv[1]))
