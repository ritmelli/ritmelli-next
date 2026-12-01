import shutil
import subprocess
import sys
import tomllib
from pathlib import Path

from ritmelli.transports import contract

STEPS = (("ci",), ("run", "types"), ("run", "lint"))
LANGS = ("en", "pt")
NPM_TIMEOUT = 300.0
NO_NPM = "the ui step needs Node with npm on the PATH: see docs/CONTRIBUTING.md"


def untranslated(root: Path) -> list[str]:
    return [
        f"{path.relative_to(root).as_posix()}: {key} lacks {lang}"
        for path in (root / "ui" / "src").glob("**/texts.toml")
        for key, text in tomllib.loads(path.read_text("utf-8")).items()
        for lang in LANGS
        if not isinstance(text, dict) or lang not in text
    ]


def main(root: Path) -> int:
    ui = root / "ui"
    if missing := untranslated(root):
        print("\n".join(missing))
        return 1
    if contract.main(["--types", str(ui / "src" / "contract.d.ts")]):
        return 1
    npm = shutil.which("npm")
    if npm is None:
        print(NO_NPM)
        return 1
    for step in STEPS:
        if subprocess.run([npm, *step], cwd=ui, timeout=NPM_TIMEOUT).returncode:
            return 1
    return 0


if __name__ == "__main__":
    sys.exit(main(Path.cwd()))
