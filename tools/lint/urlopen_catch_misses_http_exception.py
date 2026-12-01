import ast
from collections.abc import Sequence
from pathlib import Path

CALLS = ("urlopen", "HTTPConnection", "HTTPSConnection", "getresponse")
CAUGHT = ("HTTPException", "Exception")
MESSAGE = (
    "catches around an HTTP call without http.client.HTTPException, which is not"
    " an OSError. Name it, or Exception."
)
Guard = tuple[int, Sequence[ast.expr | None], list[ast.stmt]]


def name(node: ast.AST | None) -> str:
    return getattr(node, "attr", getattr(node, "id", ""))


def guards(node: ast.AST) -> list[Guard]:
    if isinstance(node, ast.Try) and node.handlers:
        types = [handler.type for handler in node.handlers]
        return [(node.handlers[0].lineno, types, node.body)]
    if not isinstance(node, ast.With):
        return []
    calls = [i.context_expr for i in node.items if isinstance(i.context_expr, ast.Call)]
    suppress = [c for c in calls if name(c.func) == "suppress"]
    return [(call.lineno, call.args, node.body) for call in suppress]


def named(types: Sequence[ast.expr | None]) -> bool:
    each = [e for t in types for e in (t.elts if isinstance(t, ast.Tuple) else [t])]
    return any(name(e) in CAUGHT for e in each)


def calls_http(body: list[ast.stmt]) -> bool:
    calls = [n for s in body for n in ast.walk(s) if isinstance(n, ast.Call)]
    return any(name(call.func) in CALLS for call in calls)


def check(_path: Path, tree: ast.Module, _source: str) -> list[tuple[int, str]]:
    found = [guard for node in ast.walk(tree) for guard in guards(node)]
    return [
        (line, MESSAGE)
        for line, types, body in found
        if calls_http(body) and not named(types)
    ]
