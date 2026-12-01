import os
from pathlib import Path

NEW = "Ritmelli"
OLD = "Vitrola"
LIBRARY = "library"


def base() -> Path:
    return Path(os.environ.get("LOCALAPPDATA") or Path.home())


def has_records(folder: Path, /) -> bool:
    try:
        with os.scandir(folder / LIBRARY) as entries:
            sizes = [e.stat().st_size for e in entries if e.name == "library.json"]
    except OSError:
        sizes = []
    return any(size > len("[]") for size in sizes)


def found(base: Path, /) -> Path:
    new, old = base / NEW, base / OLD
    if old.is_dir() and (
        not new.exists() or (not has_records(new) and has_records(old))
    ):
        return old
    return new


def is_real(folder: Path, base: Path, /) -> bool:
    reals = [
        (base / name / part).resolve() for name in (NEW, OLD) for part in ("", LIBRARY)
    ]
    return any(
        path.resolve().is_relative_to(real)
        for path in (folder, folder / LIBRARY)
        for real in reals
    )
