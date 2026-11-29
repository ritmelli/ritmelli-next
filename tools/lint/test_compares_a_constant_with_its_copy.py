import ast
from pathlib import Path

CONTAINERS = ast.Tuple | ast.List | ast.Set
MESSAGE = (
    "{} is compared with a copy of its own literal: the test fails only when one of"
    " the two changes. Test the code that reads it."
)


def imported(tree: ast.Module) -> set[str]:
    imports = [n for n in ast.walk(tree) if isinstance(n, ast.Import | ast.ImportFrom)]
    return {(a.asname or a.name).split(".")[0] for n in imports for a in n.names}


def constant(node: ast.expr, bound: set[str]) -> bool:
    name = node.attr if isinstance(node, ast.Attribute) else getattr(node, "id", "")
    root = node
    while isinstance(root, ast.Attribute):
        root = root.value
    return name.isupper() and isinstance(root, ast.Name) and root.id in bound


def literal(node: ast.expr | None) -> bool:
    if isinstance(node, ast.UnaryOp):
        return literal(node.operand)
    if isinstance(node, ast.Dict):
        return all(map(item, [*node.keys, *node.values]))
    if isinstance(node, CONTAINERS):
        return all(map(item, node.elts))
    return isinstance(node, ast.Constant)


def item(node: ast.expr | None) -> bool:
    return literal(node) or (isinstance(node, ast.Attribute) and node.attr.isupper())


def copies(test: ast.expr, bound: set[str]) -> list[str]:
    if not isinstance(test, ast.Compare):
        return []
    sides = [test.left, *test.comparators]
    pairs = zip(test.ops, sides, sides[1:], strict=False)
    equal = [(a, b) for op, a, b in pairs if isinstance(op, ast.Eq)]
    both = [*equal, *[(b, a) for a, b in equal]]
    return [ast.unparse(a) for a, b in both if constant(a, bound) and literal(b)]


def check(path: Path, tree: ast.Module, _source: str) -> list[tuple[int, str]]:
    if not path.name.endswith("_test.py"):
        return []
    bound = imported(tree)
    asserts = [node for node in ast.walk(tree) if isinstance(node, ast.Assert)]
    return [
        (node.lineno, MESSAGE.format(name))
        for node in asserts
        for name in copies(node.test, bound)
    ]
