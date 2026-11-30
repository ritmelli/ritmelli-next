import shutil
import subprocess
import sys
from pathlib import Path

from ritmelli.transports import contract

STEPS = (("ci",), ("run", "types"), ("run", "lint"))
NO_NPM = "the ui step needs Node with npm on the PATH: see docs/CONTRIBUTING.md"


def main(root: Path) -> int:
    ui = root / "ui"
    if contract.main(["--types", str(ui / "src" / "contract.d.ts")]):
        return 1
    npm = shutil.which("npm")
    if npm is None:
        print(NO_NPM)
        return 1
    for step in STEPS:
        if subprocess.run([npm, *step], cwd=ui).returncode:
            return 1
    return 0


if __name__ == "__main__":
    sys.exit(main(Path.cwd()))
