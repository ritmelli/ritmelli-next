import ast
from pathlib import Path

import check_skips_annotated_assignment as rule
import pytest

OCCURRENCES = {
    "#86": (
        "tools/lint/installed_name_as_bare_literal.py",
        35,
        """\
if isinstance(node, ast.Assign):
    known.update(pairs(node.targets[0], node.value, known))
""",
    ),
    "#148": (
        "tools/lint/scenarios_past_the_file_limit.py",
        52,
        "assigned = [node for node in tree.body if isinstance(node, ast.Assign)]\n",
    ),
}
MATCH = """\
match node:
    case ast.Assign():
        pass
"""
TUPLE = "TYPES = (ast.Assign, ast.AugAssign)\n"
NOT_A_READ = "def pairs(node: ast.Assign) -> ast.Assign:\n    return node\n"
NAMED_FOR_IT = "def test_an_annotated_assignment_cannot_pack() -> None: ...\n"


def flagged(root: Path, where: str, source: str, test: str = "") -> list[int]:
    path = Path(where)
    (root / path.parent).mkdir(parents=True, exist_ok=True)
    (root / path.with_name(f"{path.stem}_test.py")).write_text(test, "utf-8")
    return [line for line, _ in rule.check(path, ast.parse(source), source, root)]


@pytest.mark.parametrize("pr", OCCURRENCES)
def test_it_flags_each_occurrence(pr: str, tmp_path: Path) -> None:
    where, line, source = OCCURRENCES[pr]
    assert flagged(tmp_path, where, "\n" * (line - 1) + source) == [line]


@pytest.mark.parametrize("pr", OCCURRENCES)
def test_the_rule_that_reads_both_forms_passes(pr: str, tmp_path: Path) -> None:
    where, _, source = OCCURRENCES[pr]
    both = source.replace("ast.Assign", "ast.Assign | ast.AnnAssign")
    assert flagged(tmp_path, where, both) == []


def test_a_match_or_a_tuple_of_types_reads_it_and_a_type_hint_does_not(
    tmp_path: Path,
) -> None:
    sources = (MATCH, TUPLE, NOT_A_READ)
    found = [flagged(tmp_path, "tools/lint/planted.py", s) for s in sources]
    assert found == [[2], [1], []]
    both = MATCH.replace("ast.Assign()", "ast.Assign() | ast.AnnAssign()")
    assert flagged(tmp_path, "tools/lint/planted.py", both) == []


def test_a_test_named_for_the_annotated_form_or_a_file_not_a_rule_passes(
    tmp_path: Path,
) -> None:
    assert flagged(tmp_path, "tools/lint/planted.py", TUPLE, NAMED_FOR_IT) == []
    others = ("tools/lint/planted_test.py", "tools/lint/ruff/E731/pr1.py", "src/a.py")
    found = [rule.check(Path(p), ast.parse(TUPLE), TUPLE, tmp_path) for p in others]
    assert found == [[], [], []]
