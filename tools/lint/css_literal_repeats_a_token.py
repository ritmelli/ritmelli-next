import ast
import re
from collections import defaultdict
from pathlib import Path

FILES = "ui/src/**/*.css"
BASE = Path("ui/src/base.css")
TOKENS_BLOCK = re.compile(r":root\s*\{[^}]*\}")
TOKEN = re.compile(r"(--[\w-]+):\s*#([\dA-F]{6});", re.IGNORECASE)
LITERAL = re.compile(
    r"rgba?\(\s*(\d+)[\s,]+(\d+)[\s,]+(\d+)[^)]*\)|#([\dA-F]{6})", re.IGNORECASE
)
MESSAGE = (
    "{} repeats {} of ui/src/base.css. Write the var(), and for an alpha of N%,"
    " color-mix(in srgb, var(--name) N%, transparent)."
)


def color(literal: re.Match[str]) -> int:
    if literal[4]:
        return int(literal[4], 16)
    red, green, blue = map(int, literal.group(1, 2, 3))
    return red << 16 | green << 8 | blue


def tokens(base: str) -> dict[int, list[str]]:
    found: dict[int, list[str]] = defaultdict(list)
    for name, value in TOKEN.findall("".join(TOKENS_BLOCK.findall(base))):
        found[int(value, 16)].append(name)
    return found


TOKENS = tokens((Path(__file__).parents[2] / BASE).read_text("utf-8"))


def check(path: Path, _tree: ast.Module, source: str) -> list[tuple[int, str]]:
    roots = TOKENS_BLOCK.finditer(source if path == BASE else "")
    skipped = [range(*root.span()) for root in roots]
    found: list[tuple[int, str]] = []
    for literal in LITERAL.finditer(source):
        names = " or ".join(f"var({n})" for n in TOKENS.get(color(literal), []))
        if names and not any(literal.start() in block for block in skipped):
            line = source.count("\n", 0, literal.start()) + 1
            found.append((line, MESSAGE.format(literal[0], names)))
    return found
