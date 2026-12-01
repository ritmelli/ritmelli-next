# Review

This file says when a review stops. Where another review rule disagrees, this file wins.

## Rounds

- Every PR has the number of review rounds that `rounds` in `review.toml` sets. The first round has three reviewers, one per lens; each other round has one. `.claude/workflows/pr.js` runs them.
- A round reads what changed since the round before; when nothing changed, it reads the whole PR.
- `## Review` in the PR body has a `Round <n>` line for each round and the line `No open findings.` once none is open. The Body step of the Budget check requires them, with the `review.toml` of the base branch.

## Findings

- A finding blocks only with the command the reviewer ran and its output. Without them, it is dropped.
- An input that can only be built by hand does not block.
- It is one of three kinds: `bug` (a wrong result or a crash), `leftover` (something that does nothing now) or `rule` (a written rule broken, that no check catches yet).
- Each round walks each group of "Findings no lint rule catches" whose paths the diff touches, and always "Every PR".
- For each item of those groups, the round says whether it occurs.
- An item that occurs is a finding like any other, with the command and its output.
- Before the fix, run the command again. A finding that does not reproduce is dropped.
- Personal taste is not a finding.
- Every finding that reproduced is recorded with `tools/finding.py record`, after its name is checked with `tools/finding.py list` or against the titles alone (`gh issue list --label finding --state all --limit 1000 --json title`).
- A pattern that no written rule names is not a finding of the PR: the review lists it apart, with file:line, the command that shows it and its output, and the author records each one that reproduces with `tools/finding.py record --kind pattern`, with no fix in the PR. That kind refuses a name of "Findings no lint rule catches".
- The fix for a finding changes a scenario of the command. It does not add one.
- A finding that was turned down does not come back without a new argument.
- The Mutation check changes each line the PR changed, one change at a time, and shows each change that no test of the file's folder or of a folder above it caught. Each survivor gets the first answer that fits:
  1. The line does not need to exist: the code leaves.
  2. The test that should catch it is weak: that test is fixed, such as an `endswith` that takes any end becoming an exact comparison.
  3. A behavior has no test: a new scenario comes in, within the limits of AGENTS.md.
- A change that alters nothing the code does goes in `tools/mutation/equivalent.toml`: a `[[mutant]]` with the `file`, `function` and `change` the check printed, and `why`. The reviewer judges each entry.
- Run it on a commit with `uv run python tools/mutation/mutate.py $(git merge-base origin/main HEAD)`.

## Findings no lint rule catches

### Any code

Every code file: `*.py`, `*.spec`, `*.ps1`, `*.iss`, `*.bat`, `*.cpp`, `*.h` and `*.yml`.

- `hand-rolled-library-call`: a loop or a walk that does what a library call already does (#34).
- `assert-repeats-earlier-check`: an `assert` or a check that repeats an earlier one (#37).
- `timeout-skips-the-restore`: a call that runs past its timeout and skips the step that puts the old state back (#43).
- `scenario-passes-without-the-rule`: a test or a scenario that still passes when a part of the code it tests is cut by hand, such as a condition, an item of a list, an `except` or the `context=tls()` of a `urlopen` call (#81).
- `check-satisfied-by-generic-text`: a check that matches text so generic it passes without the thing it looks for (#111).
- `check-passes-on-empty-read`: a check that passes when it reads nothing, because it does not require the lines or files it compares (#131).
- `error-text-names-another-cause`: an error text that names a cause other than the one that failed, or one text for two causes (#141).
- `fix-brings-no-scenario`: a fix whose failing input ran only by hand or outside the repo, with no scenario next to the code (#145).

### Checks

Lint rules, CI steps, check scripts and the root files that hold a rule or an exemption of a check: `tools/**`, `.github/**`, `ruff.toml`, `.importlinter`, `pyrightconfig.json`, `pytest.ini`, `kinds.toml`, `conftest.py`, `pyproject.toml`, `.gitignore`, `.gitattributes`, `review.toml`, which holds the number of review rounds, and `.claude/**`, where the workflows hold the rules the checks cannot see.

- `check-matches-a-common-word`: a check that keys on a common word, such as `remove` or `start`, so code that means something else fails it or passes it (#109).
- `exemption-wider-than-its-reason`: an exemption that lets through more than the case it was made for, such as every function named `test*` in any file (#123).
- `rule-scope-narrower-than-its-text`: a lint rule that reads fewer files or cases than the written rule it enforces (#130).
- `check-fails-a-correct-form`: a check that fails or crashes on a correct form of what it reads, such as a keyword argument or a host with a port (#161).
- `shared-list-read-two-ways`: a list or a file that two places read by different rules, such as a line of a paths file taken as a literal prefix in one and as a git pathspec in the other (#175).

### Tests

The files pytest collects: `*_test.py` and `*_measure.py`.

- `test-input-no-mutation-fails`: a test input that no mutation of the code makes fail, so the tests catch the same mutations without it (#157).

### Docs and comments

`*.md`, the comments and docstrings in `*.py`, and the comments in `*.ps1`, `*.iss`, `*.yml`, `*.cpp`, `*.h`, `*.bat` and `*.psd1`.

- `doc-sentence-repeats-a-nearby-one`: a sentence that says again what a nearby sentence, step or table row of the same file says (#200).

### Every PR

Every PR: its body, its proof and every file of its diff.

- `guard-for-hand-built-state`: a `try`, an `if`, a `match` case, a branch of a check or a part of a pattern that handles or matches a state or a form only a hand-built input reaches, such as `ast.AsyncFunctionDef` in a repo with no `async def` (#46).
- `cut-missing-from-pr-body`: a port that leaves something out that the PR body does not list (#55).
- `overstated-claim-in-pr-body`: the PR body or a commit message claims more than the diff or the proof shows (#83).
- `comment-states-false-fact`: a comment, a docstring, a doc or the `proof` of a kind that states something false, such as a step that leaves out a condition the code keeps (#84).
- `wrong-count-in-pr-body`: a number in the PR body that its own command, run again, does not give (#93).
- `cut-effect-missing-from-pr-body`: a cut the PR body lists without what it changes, such as a case it now lets through or a step that now runs first (#102).
- `proof-script-leaves-pc-changed`: a proof script that leaves the PC other than it found it, on its way out or when it dies halfway (#132).
- `proof-run-by-a-commit-author`: a proof item that only an author of the head's commits ran, with no verifier that did not write the code (#143).
- `doc-rule-the-check-refuses`: docs that teach something a check refuses (#97).

## What does not count

- No score from 0 to 10 in the review of a PR: only the council of a stage plan gives one (docs/process.md).
- No new verification tool in a PR.
- More test lines than product lines is a note for the reviewer, not a block.
