import ast
from pathlib import Path

import debug_echo_left_in_step as rule
import pytest

WINDOWS = r"""        run: |
          files=$(git diff --name-only "$BASE...$HEAD" -- src/ritmelli/machine/ src/ritmelli/ports/ src/ritmelli/update/ \
            src/ritmelli/app.py filter/ installer/)
          echo "$files"
          if [ -n "$files" ]; then echo run=true; else echo run=false; fi | tee -a "$GITHUB_OUTPUT"
"""
LABELS = r"""          if ((lines < 10)); then want+=(size:XS)
          elif ((lines < 30)); then want+=(size:S)
          elif ((lines < 100)); then want+=(size:M)
          elif ((lines <= 400)); then want+=(size:L)
          else want+=(size:over-400)
          fi
          echo "$lines counted lines: ${want[*]}"
          wanted=$(printf '%s\n' "${want[@]}")
"""
CASES = {
    "#39": (".github/workflows/windows.yml", 26, WINDOWS, 29),
    "#168": (".github/workflows/labels.yml", 53, LABELS, 59),
}
SOMETHING_READS_IT = r"""
          echo "run=$run" >> "$GITHUB_OUTPUT"
          echo "BASE=$BASE" >> "$GITHUB_ENV"
          echo "$lines counted lines: ${want[*]}" | tee -a "$GITHUB_STEP_SUMMARY"
          echo "::error::$file is outside the kind $name"
          echo "::warning::$label is not a label of this repo: create it"
          echo "::notice::$lines counted lines"
          echo "8aca8db96f1b94770f1b0d72b6dddcb1ebb8123cb3712530b08cc387b349a3d8  $RUNNER_TEMP/actionlint.tar.gz" | sha256sum -c
          echo "::add-mask::$token"
          {
            echo "$files"

          } >> "$GITHUB_OUTPUT"
          if [ -n "$files" ]; then
            echo "run=$files"
          elif [ -n "$BASE" ]; then
            echo "run=$BASE"
          else
            echo "run=$none"
          fi >> "$GITHUB_OUTPUT"
          while IFS= read -r file; do
            echo "- $file"
          done <<< "$files" | tee -a "$GITHUB_STEP_SUMMARY"
          echo "run=$run" \
            >> "$GITHUB_OUTPUT"
"""
NOTHING_READS_IT = r"""          while IFS= read -r file; do
            echo "$file"
          done < <(git diff --name-only | sort)
"""


def flagged(path: str, first: int, step: str) -> list[int]:
    assert Path(path).match(rule.FILES)
    source = "\n" * (first - 1) + step
    return [line for line, _ in rule.check(Path(path), ast.parse(""), source)]


@pytest.mark.parametrize("pr", CASES)
def test_it_flags_each_occurrence(pr: str) -> None:
    path, first, step, line = CASES[pr]
    assert flagged(path, first, step) == [line]


def test_only_an_echo_that_nothing_reads_is_flagged() -> None:
    step = SOMETHING_READS_IT + "          echo run=true\n" + NOTHING_READS_IT
    assert flagged(".github/workflows/check.yml", 1, step) == [28]
