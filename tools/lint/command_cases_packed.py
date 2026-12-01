import ast
from pathlib import Path
from typing import TypeGuard

RUNNER = "ritmelli.testing"
WALKS = (ast.For, ast.ListComp, ast.SetComp, ast.GeneratorExp, ast.DictComp)
HELD = {
    "src/ritmelli/features/mix/volume_test.py": 3,
    "src/ritmelli/features/pairing/pair_test.py": 1,
    "src/ritmelli/features/pairing/show_pairing_test.py": 1,
    "src/ritmelli/features/queue/enqueue_test.py": 2,
    "src/ritmelli/features/queue/previous_test.py": 1,
    "src/ritmelli/features/session/duck_test.py": 2,
}
MESSAGE = (
    "the command runs for several cases in one loop or list. Write each case as a test"
    " or as a case of a parametrize, which scenarios-past-the-file-limit counts."
)


def runs(node: ast.AST) -> list[ast.Call]:
    calls = [n for n in ast.walk(node) if isinstance(n, ast.Call)]
    return [call for call in calls if ast.unparse(call.func) == "run"]


def names(node: ast.AST) -> set[str]:
    return {n.id for n in ast.walk(node) if isinstance(n, ast.Name)}


def packed(node: ast.AST) -> TypeGuard[ast.expr | ast.stmt]:
    if isinstance(node, ast.List | ast.Tuple):
        return sum(len(runs(item)) for item in node.elts) >= 2
    if not isinstance(node, WALKS):
        return False
    target = node.target if isinstance(node, ast.For) else node.generators[0].target
    fed = {name for call in runs(node) for name in names(call)}
    return not names(target).isdisjoint(fed)


def check(path: Path, tree: ast.Module, _source: str) -> list[tuple[int, str]]:
    imported = [n.module for n in tree.body if isinstance(n, ast.ImportFrom)]
    if RUNNER not in imported:
        return []
    lines = sorted({n.lineno for n in ast.walk(tree) if packed(n)})
    held = len(lines) <= HELD.get(path.as_posix(), 0)
    return [] if held else [(line, MESSAGE) for line in lines]
