import ast
from pathlib import Path

FUNCTIONS = (ast.FunctionDef, ast.AsyncFunctionDef)
MESSAGE = "the local {0} hides the module's {0}. Rename the local."


def module_names(tree: ast.Module) -> set[str]:
    names: set[str] = set()
    for node in tree.body:
        if isinstance(node, (*FUNCTIONS, ast.ClassDef)):
            names.add(node.name)
        elif isinstance(node, ast.Import | ast.ImportFrom):
            names.update((a.asname or a.name).split(".")[0] for a in node.names)
    return names


def local_names(function: ast.AST) -> list[tuple[int, str | None]]:
    nodes = list(ast.walk(function))
    named = [n for n in nodes if isinstance(n, ast.Name)]
    stored = [n for n in named if isinstance(n.ctx, ast.Store)]
    caught = [n for n in nodes if isinstance(n, ast.ExceptHandler)]
    return [(n.lineno, n.id) for n in stored] + [(n.lineno, n.name) for n in caught]


def check(_path: Path, tree: ast.Module, _source: str) -> list[tuple[int, str]]:
    names = module_names(tree)
    functions = [n for n in ast.walk(tree) if isinstance(n, FUNCTIONS)]
    found = {pair for f in functions for pair in local_names(f) if pair[1] in names}
    return [(line, MESSAGE.format(name)) for line, name in sorted(found)]
