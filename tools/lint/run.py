"""Check our lint rules, then run each one on the .py, .pyi and .spec files of src/,
installer/, tools/ and typings/.

A rule is tools/lint/<name>.py with check(path, tree, source) -> [(line, message)].
The path is relative to the repository root; the tree is the ast of the source.
A rule that sets FILES, a glob from the root, runs on those files instead, with an empty tree.
No rule gets a file under tools/lint/ruff/, the cases ruff_cases_test.py runs ruff on."""

import ast
import importlib.util
import re
import runpy
import sys
from collections.abc import Callable
from pathlib import Path
from unittest import mock

import pytest

ROOT = Path(__file__).resolve().parents[2]
FOLDERS = ("src", "installer", "tools", "typings")
SOURCES = (".py", ".pyi", ".spec")
MODULES = {"ast", "re", "tokenize", "pathlib", "dataclasses", "typing", "collections"}
MAX_LINES = 60

Check = Callable[[Path, ast.Module, str], list[tuple[int, str]]]


def rules(lint: Path) -> list[Path]:
    paths = sorted(lint.glob("*.py"))
    return [p for p in paths if p.name != "run.py" and not p.stem.endswith("_test")]


def imported(tree: ast.Module) -> list[str]:
    names: list[str] = []
    for node in ast.walk(tree):
        if isinstance(node, ast.Import):
            names += [alias.name for alias in node.names]
        elif isinstance(node, ast.ImportFrom):
            names.append("." * node.level + (node.module or ""))
    return names


def passes_emptied(rule: Path, test: Path) -> bool:
    spec = importlib.util.spec_from_file_location(rule.stem, rule)
    emptied = importlib.util.module_from_spec(spec)
    with mock.patch.dict(sys.modules, {rule.stem: emptied}):
        spec.loader.exec_module(emptied)
        emptied.check = lambda *_: []
        rootdir = f"--rootdir={rule.parents[2]}"
        args = [str(test), rootdir, "-p", "no:terminal", "-p", "no:cacheprovider"]
        return pytest.main(args) == 0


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
    if not found and passes_emptied(rule, test):
        found.append(
            f"tools/lint/{test.name}: passes with the rule emptied."
            " Test it on its occurrences."
        )
    return found


def hits(root: Path, name: str, check: Check, paths: list[Path]) -> list[str]:
    found: list[str] = []
    for path in paths:
        where = path.relative_to(root)
        source = path.read_text(encoding="utf-8")
        python = path.suffix in SOURCES
        tree = ast.parse(source if python else "", filename=str(where))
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
        for rule in rules(lint):
            loaded = runpy.run_path(str(rule))
            paths = sorted(root.glob(loaded["FILES"])) if "FILES" in loaded else python
            given = [p for p in paths if not p.is_relative_to(lint / "ruff")]
            found += hits(root, rule.stem.replace("_", "-"), loaded["check"], given)
    for line in found:
        print(line)
    return 1 if found else 0


if __name__ == "__main__":
    sys.exit(main(ROOT))
