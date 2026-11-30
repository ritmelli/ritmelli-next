import ast
from pathlib import Path
from typing import TypeGuard

LITERALS = (ast.Tuple, ast.List, ast.Set)
MESSAGE = "a literal starred inside a literal. Write its items directly."


def starred(node: ast.AST) -> TypeGuard[ast.Tuple | ast.List | ast.Set]:
    if not isinstance(node, LITERALS):
        return False
    stars = [item for item in node.elts if isinstance(item, ast.Starred)]
    return any(isinstance(star.value, LITERALS) for star in stars)


def check(_path: Path, tree: ast.Module, _source: str) -> list[tuple[int, str]]:
    return [(node.lineno, MESSAGE) for node in ast.walk(tree) if starred(node)]
