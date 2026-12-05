import ast
import re
from pathlib import Path

FILES = "ui/src/**/*.js"
TAG = re.compile(r'<dialog\b[^>]*>|<\w+\s[^>]*role="(?:alert)?dialog"[^>]*>')
MADE = re.compile(
    r'createElement\("dialog"\)|setAttribute\("role", "(?:alert)?dialog"\)'
)
NAME = re.compile(r"aria-label|ariaLabel")
MESSAGE = (
    "a dialog with no accessible name, so a screen reader announces it bare."
    " Set aria-labelledby or aria-label in its tag, or on the line that makes it"
    " or the next one."
)


def check(_path: Path, _tree: ast.Module, source: str) -> list[tuple[int, str]]:
    lines = source.splitlines()
    tags = [
        source[: tag.start()].count("\n") + 1
        for tag in TAG.finditer(source)
        if not NAME.search(tag[0])
    ]
    made = [
        n
        for n, line in enumerate(lines, 1)
        if MADE.search(line) and not NAME.search(" ".join(lines[n - 1 : n + 1]))
    ]
    return [(n, MESSAGE) for n in tags + made]
