import ast
import re
from pathlib import Path

PYTEST_INI = (ROOT := Path(__file__).resolve().parents[2]) / "pytest.ini"
FOLDERS = ("src", "installer", "tools", "migration")
CASES = Path("tools/lint/ruff")
TESTS = re.findall("python_files = (.+)", PYTEST_INI.read_text("utf-8"))[0].split()
MESSAGE = "no code in the repo reads {}. Delete it, or add it with its reader."


def module_reads(tree: ast.Module) -> set[tuple[str, str]]:
    imports = [n for n in ast.walk(tree) if isinstance(n, ast.Import | ast.ImportFrom)]
    bound = {a.asname or a.name: a.name for n in imports for a in n.names}
    found: set[tuple[str, str]] = set()
    for node in ast.walk(tree):
        if isinstance(node, ast.Attribute) and isinstance(node.value, ast.Name):
            found.add((bound.get(node.value.id, ""), node.attr))
        elif isinstance(node, ast.ImportFrom):
            module = (node.module or "").split(".")[-1]
            found.update((module, alias.name) for alias in node.names)
    return found


def read_elsewhere(root: Path) -> set[tuple[str, str]]:
    paths = list(root.glob("*.py"))
    paths += (p for f in FOLDERS for p in (root / f).rglob("*.py"))
    read: set[tuple[str, str]] = set()
    for path in [p for p in paths if not p.is_relative_to(root / CASES)]:
        read |= module_reads(ast.parse(path.read_text("utf-8")))
    return read


READ = read_elsewhere(ROOT)


def targets(node: ast.stmt) -> list[ast.expr]:
    if isinstance(node, ast.Assign):
        return node.targets
    return [node.target] if isinstance(node, ast.AnnAssign) else []


def defined(node: ast.stmt, path: Path) -> list[tuple[int, str]]:
    if isinstance(node, ast.FunctionDef):
        test = node.name.startswith("test") and any(map(path.match, TESTS))
        registered = {ast.unparse(d) for d in node.decorator_list} - {"pytest.fixture"}
        return [] if test or registered else [(node.lineno, node.name)]
    names = [t for t in targets(node) if isinstance(t, ast.Name) and t.id.isupper()]
    return [(name.lineno, name.id) for name in names]


def check(path: Path, tree: ast.Module, _source: str) -> list[tuple[int, str]]:
    stem = path.parent.name if path.stem == "__init__" else path.stem
    names = [n for n in ast.walk(tree) if isinstance(n, ast.Name)]
    known = {name for module, name in READ if module == stem}
    known |= {n.id for n in names if isinstance(n.ctx, ast.Load)}
    known |= {n.arg for n in ast.walk(tree) if isinstance(n, ast.arg)}
    body = [] if path.suffix == ".pyi" else tree.body
    found = [pair for node in body for pair in defined(node, path)]
    return [(line, MESSAGE.format(name)) for line, name in found if name not in known]
