import ast
from pathlib import Path

FUNCTIONS = (ast.FunctionDef, ast.AsyncFunctionDef)
TESTED = (ast.If, ast.While, ast.IfExp, ast.Assert)
EMPTY = {"0", "[]", "list()", "set()"}
GROWS = {"append", "extend", "add"}
FLAG = "{} is read only as yes or no. Keep a bool."
UNREAD = "nothing reads {}. Drop it, or read what it holds."


def tested(nodes: list[ast.AST]) -> set[int]:
    tests: list[ast.expr] = [n.test for n in nodes if isinstance(n, TESTED)]
    unary = [n for n in nodes if isinstance(n, ast.UnaryOp)]
    tests += [n.operand for n in unary if isinstance(n.op, ast.Not)]
    calls = [n for n in nodes if isinstance(n, ast.Call)]
    tests += [a for n in calls if ast.unparse(n.func) == "bool" for a in n.args]
    for test in tests:
        if isinstance(test, ast.BoolOp):
            tests += test.values
    return set(map(id, tests))


def grown(nodes: list[ast.AST]) -> set[int]:
    called = {id(n.func) for n in nodes if isinstance(n, ast.Call)}
    adds = [n for n in nodes if isinstance(n, ast.AugAssign)]
    names: list[ast.expr] = [n.target for n in adds if isinstance(n.op, ast.Add)]
    methods = [n for n in nodes if isinstance(n, ast.Attribute) and n.attr in GROWS]
    names += [n.value for n in methods if id(n) in called]
    return set(map(id, names))


def starts(nodes: list[ast.AST]) -> list[ast.Name]:
    assigns = [n for n in nodes if isinstance(n, ast.Assign) and len(n.targets) == 1]
    bound = [(n.targets[0], n.value) for n in assigns]
    bound += [(n.target, n.value) for n in nodes if isinstance(n, ast.AnnAssign)]
    empty = [t for t, value in bound if value and ast.unparse(value) in EMPTY]
    return [t for t in empty if isinstance(t, ast.Name)]


def found_in(function: ast.AST) -> list[tuple[int, str]]:
    nodes = list(ast.walk(function))
    grew, tests = grown(nodes), tested(nodes)
    found: list[tuple[int, str]] = []
    for start in starts(nodes):
        uses = [n for n in nodes if isinstance(n, ast.Name) and n.id == start.id]
        read = [n for n in uses if n is not start and id(n) not in grew]
        if len(read) < len(uses) - 1 and all(id(n) in tests for n in read):
            found.append((start.lineno, (FLAG if read else UNREAD).format(start.id)))
    return found


def check(_path: Path, tree: ast.Module, _source: str) -> list[tuple[int, str]]:
    functions = [n for n in ast.walk(tree) if isinstance(n, FUNCTIONS)]
    return list(dict.fromkeys(pair for f in functions for pair in found_in(f)))
