import ast
import re
from pathlib import Path

FILES = ".github/workflows/*.yml"
ECHO = re.compile(r"\s*echo\s+(.*)")
VARIABLE = re.compile(r"\$[A-Za-z_]")
MORE_THAN_AN_ECHO = re.compile(r"[|>]|\\$")
WORKFLOW_COMMAND = re.compile(r'"?::[a-z]')
BRANCH = re.compile(r"\s*(else|elif)")
SENDS_THE_BLOCK = re.compile(r"\s*(\}|fi|done)\s*[|>]")
MESSAGE = (
    "an echo that only prints a variable to the log. Drop it, or send it to"
    " $GITHUB_OUTPUT, $GITHUB_STEP_SUMMARY or a ::error::."
)


def only_prints_a_variable(line: str) -> bool:
    echo = ECHO.fullmatch(line)
    if echo is None or MORE_THAN_AN_ECHO.search(echo[1]):
        return False
    return bool(VARIABLE.search(echo[1])) and not WORKFLOW_COMMAND.match(echo[1])


def indent(line: str) -> int:
    return len(line) - len(line.lstrip())


def block_sends_it(after: list[str], depth: int) -> bool:
    outer = (a for a in after if a.strip() and indent(a) < depth)
    end = next((a for a in outer if not BRANCH.match(a)), "")
    return bool(SENDS_THE_BLOCK.match(end))


def check(_path: Path, _tree: ast.Module, source: str) -> list[tuple[int, str]]:
    lines = source.splitlines()
    return [
        (n, MESSAGE)
        for n, line in enumerate(lines, 1)
        if only_prints_a_variable(line) and not block_sends_it(lines[n:], indent(line))
    ]
