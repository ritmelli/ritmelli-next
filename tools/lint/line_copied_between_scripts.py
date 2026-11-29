import ast
import re
from collections import abc, defaultdict
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
HERE = Path(__file__).resolve().relative_to(ROOT)
FOLDERS = (".github", "filter", "installer", "src", "tools")
SUFFIXES = (".ps1", ".yml", ".sh", ".bat", ".iss")
TRIVIAL = r".{0,25}$|#Requires |\$\w+Preference = "
SKIPPED = {".py": r"import |from \S+ import ", ".yml": rf"{TRIVIAL}|(- )?[\w-]+:( |$)"}
LEFT_ALONE = ("src/ritmelli/app_test.py", "src/ritmelli/machine/mic_setup_test.py")
SMALLEST_COPY = 80
MESSAGE = "{} repeats {}. Keep one copy, in a place both files use."


def script(path: Path) -> list[str]:
    lines = list(map(str.strip, (source := path.read_text("utf-8-sig")).splitlines()))
    kept = [not path.name.endswith("_test.py")] * len(lines)
    for node in [] if all(kept) else ast.walk(ast.parse(source)):
        if isinstance(node, ast.FunctionDef | ast.AsyncFunctionDef):
            for n in range(node.lineno - 1, node.end_lineno or 0):
                kept[n] = not node.name.startswith("test")
    trivial = re.compile(SKIPPED.get(path.suffix, TRIVIAL))
    return [t if kept[n] and not trivial.match(t) else "" for n, t in enumerate(lines)]


def scripts(root: Path) -> dict[str, list[str]]:
    paths = [p for f in FOLDERS for p in (root / f).rglob("*") if p.suffix in SUFFIXES]
    paths += (root / "src").rglob("*.py")
    return {p.relative_to(root).as_posix(): script(p) for p in sorted(paths)}


def run(one: list[str], two: list[str], i: int, j: int) -> range:
    while i and j and one[i - 1] == two[j - 1]:
        i, j = i - 1, j - 1
    same = [x == y for x, y in zip(one[i:], two[j:], strict=False)] + [False]
    return range(i, i + same.index(False))


def span(path: str, at: list[int], by: int) -> str:
    return f"{path}:{at[0] + by + 1}" + (f"-{at[-1] + by + 1}" if len(at) > 1 else "")


def copies(texts: dict[str, list[str]]) -> abc.Iterator[str]:
    places: dict[str, list[tuple[str, int]]] = defaultdict(list)
    for path, n in [(p, n) for p in texts for n, t in enumerate(texts[p]) if t]:
        places[texts[path][n]].append((path, n))
    pairs = [(x, y) for s in places.values() for x in s for y in s if x[0] < y[0]]
    for (a, i), (b, j) in [p for p in pairs if (p[0][0], p[1][0]) != LEFT_ALONE]:
        counted = [n for n in run(texts[a], texts[b], i, j) if texts[a][n]]
        if sum(len(texts[a][n]) for n in counted) >= SMALLEST_COPY:
            yield MESSAGE.format(span(a, counted, 0), span(b, counted, j - i))


FOUND = sorted(set(copies(scripts(ROOT))))


def check(path: Path, _tree: ast.Module, _source: str) -> list[tuple[int, str]]:
    return [(1, message) for message in FOUND] if path == HERE else []
