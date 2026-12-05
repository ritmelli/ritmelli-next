"""Check our lint rules, then run each one on the .py, .pyi and .spec files of src/,
installer/, tools/, typings/ and migration/.

A rule is tools/lint/<name>.py with check(path, tree, source) -> [(line, message)].
The path is relative to the repository root; the tree is the ast of the source.
A rule that sets FILES, a glob from the root, runs on those files instead, with an
empty tree.
No rule gets a file under tools/lint/ruff/, the cases ruff_cases_test.py
runs ruff on."""

import ast
import re
import runpy
import sys
from collections.abc import Callable
from pathlib import Path

PYTEST_INI = (ROOT := Path(__file__).resolve().parents[2]) / "pytest.ini"
FOLDERS = ("src", "installer", "tools", "typings", "migration")
SOURCES = (".py", ".pyi", ".spec")
MODULES = {"ast", "re", "tokenize", "pathlib", "dataclasses", "typing", "collections"}
MAX_LINES = 60
TESTS = re.findall("python_files = (.+)", PYTEST_INI.read_text("utf-8"))[0].split()

Check = Callable[[Path, ast.Module, str], list[tuple[int, str]]]
Parsed = tuple[Path, ast.Module, str]


def rules(lint: Path) -> list[Path]:
    paths = sorted(lint.glob("*.py"))
    return [p for p in paths if p.name != "run.py" and not any(map(p.match, TESTS))]


def imported(tree: ast.Module) -> list[str]:
    names: list[str] = []
    for node in ast.walk(tree):
        if isinstance(node, ast.Import):
            names += [alias.name for alias in node.names]
        elif isinstance(node, ast.ImportFrom):
            names.append("." * node.level + (node.module or ""))
    return names


def refusals(rule: Path) -> list[str]:
    where, test = f"tools/lint/{rule.name}", rule.with_name(f"{rule.stem}_test.py")
    found: list[str] = []
    if not test.exists():
        found.append(f"{where}: no tools/lint/{test.name}. Test it on its occurrences.")
    elif len(set(re.findall(r"#(\d+)", test.read_text(encoding="utf-8")))) < 2:
        found.append(
            f"tools/lint/{test.name}: cites fewer than two PRs. Cite each as #<n>."
        )
    source = rule.read_text(encoding="utf-8")
    if (lines := len(source.splitlines())) > MAX_LINES:
        found.append(f"{where}: {lines} lines, over {MAX_LINES}.")
    for name in imported(ast.parse(source)):
        if name.split(".")[0] not in MODULES:
            allowed = ", ".join(sorted(MODULES))
            found.append(f"{where}: imports {name}. A rule imports only {allowed}.")
    return found


def parse(root: Path, paths: list[Path], parsed: dict[Path, Parsed]) -> list[Parsed]:
    for path in (p for p in paths if p not in parsed):
        where = path.relative_to(root)
        source = path.read_text(encoding="utf-8")
        python = path.suffix in SOURCES
        tree = ast.parse(source if python else "", filename=str(where))
        parsed[path] = where, tree, source
    return [parsed[p] for p in paths]


def hits(name: str, check: Check, files: list[Parsed]) -> list[str]:
    found: list[str] = []
    for where, tree, source in files:
        for line, message in check(where, tree, source):
            found.append(f"{where.as_posix()}:{line}: {name}: {message}")
    return found


def main(root: Path) -> int:
    lint = root / "tools" / "lint"
    found = [line for rule in rules(lint) for line in refusals(rule)]
    if not found:
        python = sorted(
            p for f in FOLDERS for p in (root / f).rglob("*") if p.suffix in SOURCES
        )
        parsed: dict[Path, Parsed] = {}
        for rule in rules(lint):
            loaded = runpy.run_path(str(rule))
            paths = sorted(root.glob(loaded["FILES"])) if "FILES" in loaded else python
            given = [p for p in paths if not p.is_relative_to(lint / "ruff")]
            files = parse(root, given, parsed)
            found += hits(rule.stem.replace("_", "-"), loaded["check"], files)
    for line in found:
        print(line)
    return 1 if found else 0


if __name__ == "__main__":
    sys.exit(main(ROOT))
