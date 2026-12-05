import ast
import re
from pathlib import Path

FILES = "ui/src/**/texts.toml"
KEY_WITH_A_CAPITAL = re.compile(r'\["[^"]*[A-Z]')
MESSAGE = "a capital letter in a text key. Use snake_case, as offline.off_text."


def check(_path: Path, _tree: ast.Module, source: str) -> list[tuple[int, str]]:
    lines = enumerate(source.splitlines(), 1)
    return [(n, MESSAGE) for n, line in lines if KEY_WITH_A_CAPITAL.match(line)]
