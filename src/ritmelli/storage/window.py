from collections.abc import Mapping
from pathlib import Path

from ritmelli.storage import disk

NAME = "janela.json"
OLD_NAMES = {
    "largura": "width",
    "altura": "height",
    "x": "x",
    "y": "y",
    "maximizada": "maximized",
}


def opened(folder: Path, /) -> dict[str, int | bool]:
    data = disk.read(folder / NAME)
    if not isinstance(data, dict):
        return {}
    found: dict[str, int | bool] = {}
    for old, name in OLD_NAMES.items():
        value = data.get(old)
        if isinstance(value, int) and isinstance(value, bool) == (name == "maximized"):
            found[name] = value
    return found


def saved(folder: Path, window: Mapping[str, int | bool], /) -> None:
    data = disk.read(folder / NAME)
    kept = data.items() if isinstance(data, dict) else ()
    disk.write(
        folder / NAME,
        {key: value for key, value in kept if key not in OLD_NAMES}
        | {old: window[name] for old, name in OLD_NAMES.items() if name in window},
    )
