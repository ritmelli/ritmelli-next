import ast
import re
from pathlib import Path

SETS_SYS_PATH = re.compile(r"[\w.]+\.setattr\((sys, 'path'|'sys\.path'),")
MESSAGE = (
    "sys.path set with setattr, which clears no import cache: a package planted"
    " after an import is found only if its folder's mtime changed."
    " Use monkeypatch.syspath_prepend."
)


def check(_path: Path, tree: ast.Module, _source: str) -> list[tuple[int, str]]:
    calls = [node for node in ast.walk(tree) if isinstance(node, ast.Call)]
    return [(c.lineno, MESSAGE) for c in calls if SETS_SYS_PATH.match(ast.unparse(c))]
