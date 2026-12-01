import ast
from pathlib import Path

MESSAGE = 'read_text() with no encoding reads in the code page of the PC. Pass "utf-8".'


def check(_path: Path, tree: ast.Module, _source: str) -> list[tuple[int, str]]:
    found: list[tuple[int, str]] = []
    for node in ast.walk(tree):
        match node:
            case ast.Call(func=ast.Attribute(attr="read_text"), args=[], keywords=[]):
                found.append((node.lineno, MESSAGE))
            case _:
                pass
    return found
