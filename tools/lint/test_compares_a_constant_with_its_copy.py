import ast
import re
from pathlib import Path

PYTEST_INI = Path(__file__).resolve().parents[2] / "pytest.ini"
TESTS = re.findall("python_files = (.+)", PYTEST_INI.read_text("utf-8"))[0].split()
CONTAINERS = ast.Tuple | ast.List | ast.Set
MESSAGE = (
    "{} is compared with a copy of its own value: the test fails only when one of"
    " the two changes. Test the code that reads it."
)


def constant(node: ast.expr) -> bool:
    name = node.attr if isinstance(node, ast.Attribute) else getattr(node, "id", "")
    return name.isupper()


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


def copies(test: ast.expr) -> list[str]:
    if not isinstance(test, ast.Compare):
        return []
    sides = [test.left, *test.comparators]
    pairs = zip(test.ops, sides, sides[1:], strict=False)
    equal = [(a, b) for op, a, b in pairs if isinstance(op, ast.Eq)]
    both = [*equal, *[(b, a) for a, b in equal if not constant(a)]]
    return [
        ast.unparse(a) for a, b in both if constant(a) and (literal(b) or constant(b))
    ]


def check(path: Path, tree: ast.Module, _source: str) -> list[tuple[int, str]]:
    if not any(map(path.match, TESTS)):
        return []
    asserts = [node for node in ast.walk(tree) if isinstance(node, ast.Assert)]
    return [
        (node.lineno, MESSAGE.format(name))
        for node in asserts
        for name in copies(node.test)
    ]
