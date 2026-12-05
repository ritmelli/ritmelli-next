import ast
from pathlib import Path

ROUND_TRIP = ("json.loads", "json.dumps")
MESSAGE = (
    "json.loads(json.dumps(...)) gives back Any, so pyright stops seeing a None."
    " Send the example of a command with sent() of ritmelli.testing."
)


def check(_path: Path, tree: ast.Module, _source: str) -> list[tuple[int, str]]:
    found: list[tuple[int, str]] = []
    for node in ast.walk(tree):
        match node:
            case ast.Call(func=outer, args=[ast.Call(func=inner), *_]):
                if (ast.unparse(outer), ast.unparse(inner)) == ROUND_TRIP:
                    found.append((node.lineno, MESSAGE))
            case _:
                pass
    return found
