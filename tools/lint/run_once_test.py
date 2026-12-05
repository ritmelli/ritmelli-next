import ast
import weakref
from pathlib import Path
from typing import Any
from unittest import mock

import pytest
import run
from run_test import RULE, SOURCES, TEST, TEXT_RULE, plant

LINTED = (
    *SOURCES,
    "tools/lint/planted_call.py",
    "tools/lint/planted_call_test.py",
    "tools/lint/planted_line.py",
    "tools/lint/planted_line_test.py",
)


def test_each_file_is_parsed_once_for_all_the_rules(
    tmp_path: Path, capsys: pytest.CaptureFixture[str]
) -> None:
    lint = plant(tmp_path, RULE, TEST) / "tools" / "lint"
    rule = TEXT_RULE.replace("docs/*.txt", "src/*.py")
    (lint / "planted_line.py").write_text(rule, "utf-8")
    (lint / "planted_line_test.py").write_text(TEST, "utf-8")
    trees: list[weakref.ref[ast.Module]] = []
    alive: list[int] = []
    real = ast.parse

    def parse_and_keep_a_ref(*args: Any, **kwargs: Any) -> ast.Module:
        alive.append(sum(t() is not None for t in trees))
        trees.append(weakref.ref(tree := real(*args, **kwargs)))
        return tree

    with mock.patch.object(ast, "parse", side_effect=parse_and_keep_a_ref) as parse:
        assert run.main(tmp_path) == 1
    calls = parse.call_args_list
    named = sorted(c.kwargs["filename"] for c in calls if "filename" in c.kwargs)
    assert named == sorted(str(Path(p)) for p in LINTED)
    assert max(alive) <= 1
    out = capsys.readouterr().out
    assert out.endswith("src/a.py:2: planted-line: a planted line\n")
