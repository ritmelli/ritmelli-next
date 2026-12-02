import io
import subprocess
import sys
import tomllib
from pathlib import Path
from typing import Any, cast

LIST = Path(__file__).with_name("theme.toml")
SHOT = Path(__file__).parents[1] / "tools" / "shot.py"
SHOT_TIMEOUT = 300.0


def shot(name: str, size: str, line: dict[str, Any], folder: Path, /) -> str:
    seed = folder / f"{name}.json"
    seed.write_text(line["seed"], "utf-8")
    given = ["--seed", str(seed), "--role", line["role"], "--size", size]
    out = ["--out", str(folder / f"{name}-{size}.png")]
    command = [sys.executable, str(SHOT), *given, *out, *line["steps"]]
    done = subprocess.run(
        command,
        stdout=subprocess.PIPE,
        stderr=subprocess.STDOUT,
        encoding="utf-8",
        timeout=SHOT_TIMEOUT,
    )
    if not done.returncode:
        return f"PASS {name} {size}"
    steps = "".join(f"\n  {each}" for each in done.stdout.splitlines())
    return f"FAIL {name} {size} {line.get('fails', '')}".rstrip() + steps


def verdicts(name: str, line: dict[str, Any], folder: Path, /) -> list[str]:
    if "waits" in line:
        return [f"WAITS {name} {line['waits']}"]
    if "out" in line:
        return [f"OUT {name} {line['out']}"]
    if "steps" not in line:
        return [f"FAIL {name} {line['fails']}"]
    return [shot(name, size, line, folder) for size in line["size"].split()]


def main(folder: Path, /) -> int:
    cast(io.TextIOWrapper, sys.stdout).reconfigure(encoding="utf-8")
    folder.mkdir(parents=True, exist_ok=True)
    common = tomllib.loads(LIST.read_text("utf-8"))
    failed = False
    for name, line in common.pop("line").items():
        for verdict in verdicts(name, common | line, folder):
            print(verdict)
            failed |= verdict.startswith("FAIL")
    return int(failed)


if __name__ == "__main__":
    sys.exit(main(Path(sys.argv[1])))
