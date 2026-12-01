"""A text of installed.py written in quotes in another file. If one side changes and
the other does not, the new line stops finding what v0.7.0 left on the PC. A test
keeps the v0.7.0 value on its own, so the tests are left out."""

import ast
import re
from pathlib import Path

PYTEST_INI = (ROOT := Path(__file__).resolve().parents[2]) / "pytest.ini"
TESTS = re.findall("python_files = (.+)", PYTEST_INI.read_text("utf-8"))[0].split()
INSTALLED = "src/ritmelli/machine/installed.py"
COMMON_WORD = re.compile(r"[a-z]+")
WHERE_THE_NAMES_ARE_USED = ("src/ritmelli/app.py", "src/ritmelli/machine")


def text(node: ast.expr, known: dict[str, str]) -> str | None:
    if isinstance(node, ast.Constant) and isinstance(node.value, str):
        return node.value
    if isinstance(node, ast.FormattedValue) and isinstance(node.value, ast.Name):
        return known.get(node.value.id)
    if isinstance(node, ast.JoinedStr):
        parts = [t for part in node.values if (t := text(part, known)) is not None]
        return "".join(parts) if len(parts) == len(node.values) else None
    return None


def pairs(target: ast.expr, value: ast.expr, known: dict[str, str]) -> dict[str, str]:
    if not isinstance(target, ast.Name):
        return {}
    found = {target.id: text(value, known)}
    if isinstance(value, ast.Tuple):
        found = {f"{target.id}[{i}]": text(e, known) for i, e in enumerate(value.elts)}
    return {name: t for name, t in found.items() if t is not None}


def names(source: str) -> dict[str, list[str]]:
    known: dict[str, str] = {}
    for node in ast.parse(source).body:
        if isinstance(node, ast.Assign):
            known.update(pairs(node.targets[0], node.value, known))
        elif isinstance(node, ast.AnnAssign) and node.value:
            known.update(pairs(node.target, node.value, known))
    found: dict[str, list[str]] = {}
    for name, value in known.items():
        found.setdefault(value, []).append(name)
    return found


NAMES = names((ROOT / INSTALLED).read_text("utf-8"))


def check(path: Path, tree: ast.Module, _source: str) -> list[tuple[int, str]]:
    if path.as_posix() == INSTALLED or any(map(path.match, TESTS)):
        return []
    words = any(path.is_relative_to(used) for used in WHERE_THE_NAMES_ARE_USED)
    known = {t: n for t, n in NAMES.items() if words or not COMMON_WORD.fullmatch(t)}
    texts = [n for n in ast.walk(tree) if isinstance(n, ast.Constant)]
    strings = [(n.lineno, n.value) for n in texts if isinstance(n.value, str)]
    use = "the text of {} in ritmelli.machine.installed. Use the name."
    return [(at, use.format(" or ".join(NAMES[t]))) for at, t in strings if t in known]
