# A new machine

What a new machine needs to run the process of `docs/process.md`, and how a stage resumes on it.

## What to install

By role. Each role needs what the role above it needs.

| Role | Needs | For |
|---|---|---|
| contributor | git (on Windows, Git for Windows, which brings the Git Bash that Claude Code and the proof cards use); uv 0.12.15; gh, logged in; Node 20 or newer, with npm; Claude Code 2.1.332 or newer (the version that runs the workflows of .claude/workflows/ by name), with login | the Check, the findings, the workflows: `tools/workflows_test.py` runs Node, and the ui step of the Check runs npm |
| maintainer | the model `fable` in the Claude Code account; gh with the scope `workflow` | the final review and the merge queue; the merge of a PR that changes `.github/workflows/` |
| owner | T3 Code, with its Claude, Codex and Antigravity providers, for Opus, GPT Sol and Gemini; on Windows, an administrator account | the council of a stage plan; the proofs on the machine |

Check each version against the table:

```sh
git --version
bash --version
uv --version
gh --version
node --version
npm --version
claude --version
```

## What to configure

1. `claude`, logged in with a plan that has Opus, and Fable for the final review.
2. `gh auth login`, then `gh auth refresh -s workflow`.
3. The name and e-mail of git: `git config --global user.name` and `git config --global user.email`.
4. For the council only: T3 Code, with its Claude, Codex and Antigravity providers signed in. The council has no
   command-line way.

## What to bring back

```sh
git clone -c core.longpaths=true https://github.com/ritmelli/ritmelli-next.git
cd ritmelli-next
uv sync --locked
uv run python tools/check.py
```

On Windows, a worktree of the clone in a deep folder, such as the scratch folder of a review, holds files whose path
passes 260 characters, and git writes them only with `core.longpaths` on. Elsewhere the setting does nothing.

Then open Claude Code in the clone once, interactively, and accept its trust dialog: until then, it ignores the
permissions of `.claude/settings.json`. In a clone nobody trusted, `claude -p` loads no instruction file of the
repository either, so a `claude -p` session in the clone takes the permissions with `--settings .claude/settings.json`
and the house rules with `--append-system-prompt-file AGENTS.md`:

```sh
CLAUDE_CODE_PRINT_BG_WAIT_CEILING_MS=0 claude -p --settings .claude/settings.json \
  --append-system-prompt-file AGENTS.md --permission-mode acceptEdits "<the request>" < /dev/null
```

`CLAUDE_CODE_PRINT_BG_WAIT_CEILING_MS=0` keeps the session open until its workflow ends: without it, `claude -p` stops
a workflow 10 minutes after its last turn.

In this form, the session cannot write to `.claude/`, not even with an `Edit(.claude/**)` rule: a PR whose spec
changes `.claude/` needs a session in which the owner approves that write.

The `claude -p` that step 4 of the `stage` skill opens asks for an approval that a `claude -p` session cannot give,
and `.claude/settings.json` has no rule for it. Whoever runs the stage gives the rule in their own session: a copy of
`.claude/settings.json` in a folder of theirs, with the allow rule below added, taken by `--settings` in place of
`.claude/settings.json`. It is the narrowest rule that serves, and it still takes any option after its prefix,
`--permission-mode bypassPermissions` included (#573).

```json
"Bash(CLAUDE_CODE_PRINT_BG_WAIT_CEILING_MS=0 claude -p --settings .claude/settings.json --append-system-prompt-file AGENTS.md:*)"
```

## Resume a stage

Open Claude Code in the clone with `--add-dir <the folder of the plan>`, and ask it to resume stage `<n>` from the plan
at `<path>`. The `stage` skill, in `.claude/skills/stage/SKILL.md`, reads GitHub and runs the workflow each PR needs.

## What does not come back

- The journal of a workflow that was running. Its PR resumes from its body.
- The scratch folders.
- A plan that lived only on the old machine. Plans stay on the machine of the person who develops, as
  `docs/process.md` says. GitHub still shows what each PR did.
