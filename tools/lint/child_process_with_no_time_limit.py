import ast
import re
from pathlib import Path

PYTEST_INI = Path(__file__).resolve().parents[2] / "pytest.ini"
TESTS = re.findall("python_files = (.+)", PYTEST_INI.read_text("utf-8"))[0].split()
WAITING = ("run", "call", "check_call", "check_output")
MESSAGE = (
    "subprocess.{} with no timeout=: a child process that stalls holds the step until"
    " the job ends, and a local run for good. Give it a timeout."
)


def unlimited(call: ast.Call) -> str | None:
    if not isinstance(call.func, ast.Attribute):
        return None
    named = ast.unparse(call.func.value) == "subprocess" and call.func.attr in WAITING
    given = [keyword.arg for keyword in call.keywords]
    return call.func.attr if named and "timeout" not in given else None


def check(path: Path, tree: ast.Module, _source: str) -> list[tuple[int, str]]:
    if any(map(path.match, TESTS)):
        return []
    calls = [node for node in ast.walk(tree) if isinstance(node, ast.Call)]
    return [(c.lineno, MESSAGE.format(name)) for c in calls if (name := unlimited(c))]
