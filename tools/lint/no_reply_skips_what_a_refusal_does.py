import ast
import re
from pathlib import Path

FILES = "ui/src/**/*.js"
SENDER = "ui/src/send.js"
TEXTS = "ui/src/texts.js"
FETCH = re.compile(r"\bfetch\(")
TRY = re.compile(r"\btry\s*\{")
ELSEWHERE = (
    "a fetch outside send.js. Send with send(name, args), which turns no reply into"
    " a refusal."
)
UNCAUGHT = (
    "a fetch outside a try. With no reply it rejects, and the screen says nothing:"
    " return a refusal."
)


def open_until(source: str, start: int, at: int) -> bool:
    depth = 1
    for char in source[start:at]:
        depth += {"{": 1, "}": -1}.get(char, 0)
        if not depth:
            return False
    return True


def caught(source: str, at: int) -> bool:
    tries = TRY.finditer(source, 0, at)
    return any(open_until(source, found.end(), at) for found in tries)


def check(path: Path, _tree: ast.Module, source: str) -> list[tuple[int, str]]:
    where = path.as_posix()
    if where == TEXTS:
        return []
    message = UNCAUGHT if where == SENDER else ELSEWHERE
    return [
        (source.count("\n", 0, found.start()) + 1, message)
        for found in FETCH.finditer(source)
        if where != SENDER or not caught(source, found.start())
    ]
