import ast
import re
from pathlib import Path

FILES = ".github/workflows/*.yml"
ECHO = re.compile(r"\s*echo\s+(.*)")
VARIABLE = re.compile(r"\$\{?[A-Za-z_]")
MORE_THAN_AN_ECHO = re.compile(r"[|>;&]")
WORKFLOW_COMMAND = re.compile(r"[\"']?::(error|warning|notice)\b")
MESSAGE = (
    "an echo that only prints a variable to the log. Drop it, or send it to"
    " $GITHUB_OUTPUT, $GITHUB_STEP_SUMMARY or a ::error::."
)


def only_prints_a_variable(line: str) -> bool:
    echo = ECHO.fullmatch(line)
    if echo is None or MORE_THAN_AN_ECHO.search(echo[1]):
        return False
    return bool(VARIABLE.search(echo[1])) and not WORKFLOW_COMMAND.match(echo[1])


def check(_path: Path, _tree: ast.Module, source: str) -> list[tuple[int, str]]:
    lines = enumerate(source.splitlines(), 1)
    return [(n, MESSAGE) for n, line in lines if only_prints_a_variable(line)]
