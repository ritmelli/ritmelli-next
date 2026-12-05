import pr_body

TOP = "Kind: core\nType 3: the owner's triage picked a lint rule.\n\n## Proof\n\n"
REVIEW = "\n\n## Review\n\nRound 1 on `1234567`: one reviewer.\nNo open findings.\n"
SAID = "line {}: a local path of a PC, see docs/CONTRIBUTING.md:141"


def test_each_path_of_a_pc_fails_on_its_line() -> None:
    proof = (
        r"8. Cleanup: `C:\Users\someone\AppData\Local\Temp\scratch` removed, 12 KB.",
        "9. The search for `Mixer7Room`, `MIXER7~1` and the session id: 0 lines.",
        "The runner: `/home/someone/ritmelli-next/tools/pr_body.py`.",
        "Git Bash: `/c/Users/someone/ritmelli-next`.",
    )
    found = pr_body.broken(TOP + "\n".join(proof) + REVIEW, 1)
    assert found == [SAID.format(n) for n in range(6, 10)]


def test_the_forms_a_body_uses_pass() -> None:
    proof = (
        "8. Cleanup: the scratch folder removed, 12 KB.",
        "9. The search for paths of this PC: 0 lines (`LOCALAPPDATA` is a variable).",
        r"`C:\Program Files\Ritmelli`, `%LOCALAPPDATA%\Ritmelli`, `C:\Users\<user>`.",
        "`python mutate.py HEAD~1`, `git show origin/main:./tools/pr_body.py`.",
        "https://github.com/ritmelli/ritmelli-next/pull/1",
    )
    assert pr_body.broken(TOP + "\n".join(proof) + REVIEW, 1) == []
