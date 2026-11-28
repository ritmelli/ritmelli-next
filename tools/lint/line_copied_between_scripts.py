import ast
import re
from collections import defaultdict
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
HERE = Path(__file__).resolve().relative_to(ROOT)
FOLDERS = (".github", "filter", "installer", "src", "tools")
SUFFIXES = (".ps1", ".yml", ".sh", ".bat", ".iss")
TRIVIAL = re.compile(r".{0,25}$|#Requires |\$\w+Preference = ")
YAML_KEY = re.compile(r"(- )?[\w-]+:( |$)")
SMALLEST_COPY = 80
MESSAGE = "{} repeats {}. Keep one copy, in a place both scripts use."


def weight(text: str) -> int:
    return 0 if TRIVIAL.match(text) else len(text)


def script(path: Path) -> list[str]:
    lines = [t.strip() for t in path.read_text("utf-8-sig").splitlines()]
    return ["" if path.suffix == ".yml" and YAML_KEY.match(t) else t for t in lines]


def scripts(root: Path) -> dict[str, list[str]]:
    paths = [p for f in FOLDERS for p in (root / f).rglob("*") if p.suffix in SUFFIXES]
    return {p.relative_to(root).as_posix(): script(p) for p in sorted(paths)}


def run(one: list[str], two: list[str], i: int, j: int) -> range:
    while i and j and one[i - 1] == two[j - 1]:
        i, j = i - 1, j - 1
    same = [x == y for x, y in zip(one[i:], two[j:], strict=False)] + [False]
    return range(i, i + same.index(False))


def span(path: str, counted: list[int], shift: int) -> str:
    first, last = counted[0] + shift + 1, counted[-1] + shift + 1
    return f"{path}:{first}" + (f"-{last}" if last > first else "")


def copies(texts: dict[str, list[str]]) -> list[str]:
    places: dict[str, list[tuple[str, int]]] = defaultdict(list)
    for path, lines in texts.items():
        for n in [n for n, text in enumerate(lines) if weight(text)]:
            places[lines[n]].append((path, n))
    found: set[str] = set()
    for spots in places.values():
        for (a, i), (b, j) in [(x, y) for x in spots for y in spots if x[0] < y[0]]:
            counted = [n for n in run(texts[a], texts[b], i, j) if weight(texts[a][n])]
            if sum(len(texts[a][n]) for n in counted) >= SMALLEST_COPY:
                found.add(MESSAGE.format(span(a, counted, 0), span(b, counted, j - i)))
    return sorted(found)


FOUND = copies(scripts(ROOT))


def check(path: Path, _tree: ast.Module, _source: str) -> list[tuple[int, str]]:
    return [(1, message) for message in FOUND] if path == HERE else []
