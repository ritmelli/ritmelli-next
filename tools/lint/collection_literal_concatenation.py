import ast
from collections import Counter
from pathlib import Path
from typing import Any, cast

MESSAGE = "a tuple, list or dict literal joined to another. Write them as one literal."


def joined(body: list[ast.stmt]) -> list[int]:
    lines: list[int] = []
    literals: dict[str, type[ast.expr]] = {}
    names = [n for node in body for n in ast.walk(node) if isinstance(n, ast.Name)]
    reads = Counter(n.id for n in names if isinstance(n.ctx, ast.Load))
    for node in body:
        match node:
            case ast.AugAssign(target=ast.Name(id=name), value=value):
                if literals.get(name) is type(value):
                    lines.append(node.lineno)
            case _:
                pass
        values = [v for _, v in ast.iter_fields(node) if isinstance(v, ast.expr)]
        for each in (n for value in values for n in ast.walk(value)):
            match each:
                case ast.BinOp(left=ast.Dict(), right=ast.Name(id=name)):
                    if literals.get(name) is ast.Dict and reads[name] == 1:
                        lines.append(each.lineno)
                case _:
                    pass
        used = {n.id for n in ast.walk(node) if isinstance(n, ast.Name)}
        literals = {n: t for n, t in literals.items() if n not in used}
        match node:
            case (
                ast.Assign(
                    targets=[ast.Name(id=name)],
                    value=ast.Tuple() | ast.List() | ast.Dict() as value,
                )
                | ast.AnnAssign(
                    target=ast.Name(id=name),
                    value=ast.Tuple() | ast.List() | ast.Dict() as value,
                )
            ):
                literals[name] = type(value)
            case _:
                pass
    return lines


def check(_path: Path, tree: ast.Module, _source: str) -> list[tuple[int, str]]:
    nodes = list(ast.walk(tree))
    sums = [n for n in nodes if isinstance(n, ast.BinOp)]
    literal_sums = (n for n in sums if isinstance(n.left, ast.Tuple | ast.Dict))
    lines = [n.lineno for n in literal_sums if type(n.left) is type(n.right)]
    fields = [v for n in nodes for _, v in ast.iter_fields(n)]
    bodies = [cast(list[Any], v) for v in fields if isinstance(v, list)]
    for body in bodies:
        if all(isinstance(each, ast.stmt) for each in body):
            lines += joined(body)
    return [(line, MESSAGE) for line in lines]
