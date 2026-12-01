import ast
import re
from pathlib import Path

PYTEST_INI = (ROOT := Path(__file__).resolve().parents[2]) / "pytest.ini"
RULES = Path("tools/lint")
TESTS = re.findall("python_files = (.+)", PYTEST_INI.read_text("utf-8"))[0].split()
MESSAGE = (
    "reads ast.Assign but not ast.AnnAssign, so it misses X: str = 'a'."
    " Read both, or say why in a test with 'annotated' in its name."
)


def types(tree: ast.Module) -> list[ast.Attribute]:
    places: list[ast.expr] = []
    for node in ast.walk(tree):
        if isinstance(node, ast.Call) and ast.unparse(node.func) == "isinstance":
            places += node.args[1:]
        elif isinstance(node, ast.MatchClass):
            places.append(node.cls)
        elif isinstance(node, ast.Tuple):
            places.append(node)
    return [n for p in places for n in ast.walk(p) if isinstance(n, ast.Attribute)]


def says_why(test: Path) -> bool:
    tests = ast.parse(test.read_text("utf-8")).body
    return any(isinstance(t, ast.FunctionDef) and "annotated" in t.name for t in tests)


def check(path: Path, tree: ast.Module, _source: str) -> list[tuple[int, str]]:
    if path.parent != RULES or any(map(path.match, TESTS)):
        return []
    read = types(tree)
    lines = sorted(n.lineno for n in read if n.attr == "Assign")
    if not lines or "AnnAssign" in {n.attr for n in read}:
        return []
    test = ROOT / path.with_name(f"{path.stem}_test.py")
    return [] if says_why(test) else [(lines[0], MESSAGE)]
