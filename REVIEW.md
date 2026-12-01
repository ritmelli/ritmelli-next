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
- A pattern that no written rule names is not a finding of the PR: the review lists it apart, with file:line, the command that shows it and its output, and the author records each one that reproduces with `tools/finding.py record --kind rule`, with no fix in the PR.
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
- `check-satisfied-by-generic-text`: a check that matches text so generic it passes without the thing it looks for (#111).
- `check-passes-on-empty-read`: a check that passes when it reads nothing, because it does not require the lines or files it compares (#131).
- `fix-brings-no-scenario`: a fix whose failing input ran only by hand or outside the repo, with no scenario next to the code (#145).
- `text-pipe-in-the-windows-code-page`: a script that writes text it did not write itself, such as a title or a line of code, to a stdout or a stderr that can be a pipe on Windows, where Python encodes it in the ANSI code page, such as cp1252, and stops on a character outside it (#167).
- `cast-hides-a-none`: a value that can be `None` passed on as one that cannot, with no check behind it, in a form the ban on `typing.cast` in `ruff.toml` does not see: an annotation on an `Any`, a JSON round trip, or a `cast` outside `src/ritmelli/features/` (#255).
- `logic-copied-between-modules`: the same rule in two modules or scripts, in a form `line_copied_between_scripts` misses: other names, another shape, a copy under its 80 characters, or a folder it does not read, such as the pattern of an 11-character video id in `features/queue/enqueue.py` and `sources/youtube/ids.py` (#264).
- `name-says-what-the-value-is-not`: a name that says something other than what its value holds, such as `album_title` for the title of a song or `retrying` for the ref of a record (#356).
- `late-result-acts-after-a-stop`: a result that arrives after a stop or a close and still acts, because its effect has no `lane` the stop supersedes, such as the `FindAudio` of a quick sound, or because the stop ran before there was anything to stop, such as a window not shown yet (#381).
- `child-holds-the-folder-of-its-caller`: a process the code starts that keeps open a folder its caller deletes, as its working folder or as a folder it writes, such as a temp folder, so on Windows the delete fails while it or a process it started still runs (#415).
- `thread-with-no-work`: a thread or a timer that starts with nothing to do, or runs on after its work is gone, such as the timer of a wait that a newer one replaced (#421).
- `deadline-counts-polls-not-the-clock`: a wait whose limit counts tries, or whose each try can block past the time left, so it lasts longer than the limit it names (#491).
- `raw-exception-for-a-bad-value`: a bad value from a file, a request or a script, such as JSON of the wrong shape, an unknown language or a `q` of 0, that raises a raw `KeyError`, `IndexError`, `TypeError`, `AttributeError` or `ZeroDivisionError`, which its caller does not catch, in place of the error the code gives a bad value (#519).

### Checks

Lint rules, CI steps, check scripts and the root files that hold a rule or an exemption of a check: `tools/**`, `.github/**`, `ruff.toml`, `.importlinter`, `pyrightconfig.json`, `pytest.ini`, `kinds.toml`, `conftest.py`, `pyproject.toml`, `.gitignore`, `.gitattributes`, `review.toml`, which holds the number of review rounds, and `.claude/**`, where the workflows hold the rules the checks cannot see.

- `check-matches-a-common-word`: a check that keys on a common word, such as `remove` or `start`, so code that means something else fails it or passes it (#109).
- `exemption-wider-than-its-reason`: an exemption that lets through more than the case it was made for, such as every function named `test*` in any file (#123).
- `rule-scope-narrower-than-its-text`: a lint rule that reads fewer files or cases than the written rule it enforces (#130).
- `check-fails-a-correct-form`: a check that fails or crashes on a correct form of what it reads, such as a keyword argument or a host with a port (#161).
- `shared-list-read-two-ways`: a list or a file that two places read by different rules, such as a line of a paths file taken as a literal prefix in one and as a git pathspec in the other (#175).
- `output-held-until-the-end`: a check or a tool that prints what it found only when it ends, so a run stopped by a time limit shows none of it (#196).
- `empty-value-used-as-a-name`: an empty or missing value, such as the branch of a detached HEAD or an argument not passed to a workflow, used to build a name or a path, with nothing that stops the run or names it (#366).
- `capped-list-read-as-the-whole`: a list that a tool caps, such as `gh ... --limit` or the 100 comments `gh issue list` gives per issue, read as if it held every item (#373).
- `request-repeats-its-agent-type`: a request of a workflow that says again a rule its agent type already loads, from `.claude/agents/` or `.claude/rules.md`, such as the stop past 400 lines of `.claude/agents/pr-author.md` (#428).

### Tests

The files pytest collects: `*_test.py` and `*_measure.py`.

- `expectation-built-by-the-code-under-test`: a test whose expected value or fake comes from the code it tests, such as a refusal built with `bad_argument` or a COM fake built from the interfaces the code declares, so a mistake in that code passes (#359).
- `switch-tested-only-from-the-other-state`: a switch whose tests and proof steps do not send each value from each state, such as `on=True` sent only from off, so a command that ignores the value and flips the state, or that keeps the state once it is on, passes (#534).

### Docs and comments

`*.md`, the comments and docstrings in `*.py`, and the comments in `*.ps1`, `*.iss`, `*.yml`, `*.cpp`, `*.h`, `*.bat` and `*.psd1`.

- `doc-sentence-repeats-a-nearby-one`: a sentence that says again what a nearby sentence, step or table row of the same file says (#200).
- `doc-copy-no-check-reads`: a doc or the `why` of a `Constant` that copies a value a config file or another module holds, such as the paths of a kind in `kinds.toml`, the `rounds` of `review.toml` or the timeout of a command, with no check that compares the two (#368).

### Every PR

Every PR: its body, its proof and every file of its diff.

- `guard-for-hand-built-state`: a `try`, an `if`, a `match` case, a branch of a check or a part of a pattern that handles or matches a state or a form only a hand-built input reaches, such as `ast.AsyncFunctionDef` in a repo with no `async def` (#46).
- `cut-missing-from-pr-body`: a port that leaves something out that the PR body does not list (#55).
- `overstated-claim-in-pr-body`: the PR body or a commit message claims more than the diff or the proof shows, or names a cut wrong, such as a copy the old code never made (#83).
- `comment-states-false-fact`: a comment, a docstring, a doc or the `proof` of a kind that states something false, such as a step that leaves out a condition the code keeps or a list of the refs of `--mock` that leaves out one the code takes (#84).
- `wrong-count-in-pr-body`: a number in the PR body that its own command, run again, does not give (#93).
- `cut-effect-missing-from-pr-body`: a cut the PR body lists without what it changes, such as a case it now lets through or a step that now runs first (#102).
- `proof-script-leaves-pc-changed`: a proof script that leaves the PC other than it found it, on its way out or when it dies halfway (#132).
- `proof-run-by-a-commit-author`: a proof item that only an author of the head's commits ran, with no verifier that did not write the code (#143).
- `doc-rule-the-check-refuses`: docs that teach something a check refuses (#97).
- `scenario-passes-without-the-rule`: a test, a check or a scenario that still passes when a part of the code it tests is cut by hand, such as a condition, an item of a list, an `except`, the `context=tls()` of a `urlopen` call or an option the test's harness sets itself (#81).
- `error-text-names-another-cause`: an error text that names a cause other than the one that failed, one text for two causes, or an error text that sends the reader to a file or a section that does not say it (#141).
- `incomplete-list-in-pr-body`: a list in the PR body that reads as the whole set, such as the places a pattern occurs or what changes for a caller, and misses an item its own command shows (#156).
- `test-input-no-mutation-fails`: a test input, an assert or a scenario that no change of the code makes fail: neither a mutant of the Mutation check nor a cut by hand of a part of the code, as `scenario-passes-without-the-rule` names, so the tests catch the same changes without it (#157).
- `any-failure-taken-as-the-expected-one`: a check, a scenario, a proof item or an `except` that waits for one failure and takes any failure as that one, such as a timeout, a crash or an error raised for another cause (#164).
- `flag-with-no-reader`: a field, a key or a flag that no code reads, such as a field of a workflow's return schema or a column of `kinds.toml` that only repeats the kind's name (#201).
- `absent-value-read-two-ways`: one absence read by two rules, such as an empty text taken as absent in one line and as a value in the next, a slice that reads as its default but is left out of what a role sees, or an empty answer that stops a workflow when one agent gives it and not when another does (#223).
- `message-param-left-in-english`: a reason the app writes itself, such as `no audio file`, passed as `detail` or as a param in place of a `message()` with an `en` and a `pt`, so the `pt` text shows it in English or not at all; `features/catalog_test.py` reads the names of the params, not what the code passes in them (#248).
- `wrong-reason-in-pr-body`: the PR body gives a reason for a change, a cut or a result that a command, run again, shows false (#286).
- `name-reused-for-another-concept`: a name that GLOSSARY.md or the code already gives to one concept, used for another, such as `Track` for a row of the radio while the playback slice declares `Track` as the track on the deck (#288).
- `already-fixed-occurrence-missing-from-pr-body`: the PR of a finding does not say which of its occurrences no longer reproduce on `main`, and which PR fixed them (#303).
- `second-name-for-a-glossary-concept`: a second name for a concept that already has one, a word of GLOSSARY.md or a value of another module, such as `record` for the track on the deck or `VIDEO` for the `VIDEO_ID` of `sources/youtube/ids.py` (#354).
- `plan-ids-cited-in-pr-body`: an id of a stage plan that is not in the repo, such as P69 or Q16, cited in the PR body in place of what it stands for (#486).
- `proof-seed-changes-no-verdict`: a seed entry or a step of a proof, or a test or a step wider than its plan, whose removal changes no verdict, on the head, on the base or with a part of the rule it proves cut by hand (#541).

## What does not count

- No score from 0 to 10 in the review of a PR: only the council of a stage plan gives one (docs/process.md).
- No new verification tool in a PR.
- More test lines than product lines is a note for the reviewer, not a block.
