import ast
from pathlib import Path
from typing import TypeGuard

MESSAGE = "constants packed in one assignment. Write one constant per line."


def names(target: ast.expr, count: int) -> bool:
    if not isinstance(target, ast.Tuple | ast.List) or len(target.elts) != count:
        return False
    return all(isinstance(item, ast.Name) for item in target.elts)


def packed(node: ast.stmt) -> TypeGuard[ast.Assign]:
    if not isinstance(node, ast.Assign) or not isinstance(node.value, ast.Tuple):
        return False
    return any(names(target, len(node.value.elts)) for target in node.targets)


def uppercase(node: ast.Assign) -> bool:
    every = [n for t in node.targets for n in ast.walk(t) if isinstance(n, ast.Name)]
    return all(n.id.isupper() for n in every)


def check(_path: Path, tree: ast.Module, _source: str) -> list[tuple[int, str]]:
    found = [node for node in tree.body if packed(node)]
    for owner in ast.walk(tree):
        if isinstance(owner, ast.ClassDef):
            found += [node for node in owner.body if packed(node) and uppercase(node)]
    return [(node.lineno, MESSAGE) for node in found]
