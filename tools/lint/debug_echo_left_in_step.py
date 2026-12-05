import ast
import re
from collections.abc import Iterator
from pathlib import Path

FILES = ".github/workflows/*.yml"
ECHO = re.compile(r"\s*(?:echo|Write-Host|Write-Output)\s+(.*)")
STRING = re.compile(r'\s*("[^"]*")')
STEP = re.compile(r"\s*-\s")
SHELL_KEY = re.compile(r"\s*shell:\s*(?:powershell|pwsh)")
VARIABLE = re.compile(r"\$[A-Za-z_(]")
MORE_THAN_AN_ECHO = re.compile(r"[|>]|\\$")
WORKFLOW_COMMAND = re.compile(r'"?::')
BRANCH = re.compile(r"\s*(else|elif)")
SENDS_THE_BLOCK = re.compile(r"\s*(\}|fi|done)[^|>(]*[|>]")
CLOSES_A_VALUE = re.compile(r"\s*\}?\)")
MESSAGE = (
    "a line that only prints a variable to the log. Drop it, put it in the error, or"
    " send it to $GITHUB_OUTPUT, $GITHUB_STEP_SUMMARY or a ::notice::."
)


def printed(line: str, powershell: bool) -> str:
    if echo := ECHO.fullmatch(line):
        return "" if MORE_THAN_AN_ECHO.search(echo[1]) else echo[1]
    string = STRING.fullmatch(line) if powershell else None
    return string[1] if string else ""


def only_prints_a_variable(line: str, powershell: bool) -> bool:
    text = printed(line, powershell)
    return bool(VARIABLE.search(text)) and not WORKFLOW_COMMAND.match(text)


def run_by_powershell(lines: list[str]) -> Iterator[tuple[str, bool]]:
    powershell = False
    for line in lines:
        key = SHELL_KEY.match(line)
        powershell = bool(key) or (powershell and not STEP.match(line))
        yield line, powershell


def indent(line: str) -> int:
    return len(line) - len(line.lstrip())


def block_sends_it(after: list[str], depth: int) -> bool:
    outer = (a for a in after if a.strip() and indent(a) < depth)
    end = next((a for a in outer if not BRANCH.match(a)), "")
    return bool(SENDS_THE_BLOCK.match(end) or CLOSES_A_VALUE.match(end))


def check(_path: Path, _tree: ast.Module, source: str) -> list[tuple[int, str]]:
    lines = source.splitlines()
    return [
        (n, MESSAGE)
        for n, (line, powershell) in enumerate(run_by_powershell(lines), 1)
        if only_prints_a_variable(line, powershell)
        and not block_sends_it(lines[n:], indent(line))
    ]
