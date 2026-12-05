import contextlib
import io
import os
import subprocess
import sys
import tempfile
import tomllib
from collections.abc import Generator
from pathlib import Path
from typing import IO, Any, cast

LIST = Path(__file__).with_name("theme.toml")
SHOT = Path(__file__).parents[1] / "tools" / "shot.py"
SHOT_TIMEOUT = 300.0
TEMP = ("TMP", "TEMP", "TMPDIR")


def ended(child: "subprocess.Popen[str]", /) -> str:
    try:
        return child.communicate(timeout=SHOT_TIMEOUT)[0]
    except subprocess.TimeoutExpired:
        tree = ["taskkill", "/T", "/F", "/PID", str(child.pid)]
        subprocess.run(tree, capture_output=True, timeout=SHOT_TIMEOUT)
        return child.communicate()[0] + "FAIL timed out\n"


@contextlib.contextmanager
def browser(folder: Path, /) -> Generator[str]:
    with tempfile.TemporaryDirectory(dir=folder, ignore_cleanup_errors=True) as scratch:
        child = subprocess.Popen(
            [sys.executable, "-u", str(SHOT), "--open"],
            stdin=subprocess.PIPE,
            stdout=subprocess.PIPE,
            encoding="utf-8",
            env=os.environ | dict.fromkeys(TEMP, scratch),
        )
        try:
            yield cast(IO[str], child.stdout).readline().strip()
        finally:
            ended(child)


def shot(
    name: str, size: str, line: dict[str, Any], folder: Path, address: str, /
) -> str:
    seed = folder / f"{name}.json"
    seed.write_text(line["seed"], "utf-8")
    given = ["--seed", str(seed), "--role", line["role"], "--size", size]
    out = ["--out", str(folder / f"{name}-{size}.png"), "--browser", address]
    command = [sys.executable, "-u", str(SHOT), *given, *out, *line["steps"]]
    with tempfile.TemporaryDirectory(dir=folder, ignore_cleanup_errors=True) as scratch:
        child = subprocess.Popen(
            command,
            stdout=subprocess.PIPE,
            stderr=subprocess.STDOUT,
            encoding="utf-8",
            errors="replace",
            env=os.environ | dict.fromkeys(TEMP, scratch),
        )
        output = ended(child)
    if not child.returncode:
        return f"PASS {name} {size}"
    said = output.splitlines()
    failed = [each.removeprefix("FAIL ") for each in said if each.startswith("FAIL ")]
    issue = line["fails"] if failed == line.get(f"failing {size}") else ""
    steps = "".join(f"\n  {each}" for each in said)
    return f"FAIL {name} {size} {issue}".rstrip() + steps


def verdicts(
    name: str, line: dict[str, Any], folder: Path, address: str, /
) -> list[str]:
    if "waits" in line:
        return [f"WAITS {name} {line['waits']}"]
    if "out" in line:
        return [f"OUT {name} {line['out']}"]
    if "steps" not in line:
        return [f"FAIL {name} {line['fails']}"]
    return [shot(name, size, line, folder, address) for size in line["size"].split()]


def main(folder: Path, /) -> int:
    cast(io.TextIOWrapper, sys.stdout).reconfigure(encoding="utf-8")
    folder.mkdir(parents=True, exist_ok=True)
    common = tomllib.loads(LIST.read_text("utf-8"))
    failed = False
    with browser(folder) as address:
        for name, line in common.pop("line").items():
            for verdict in verdicts(name, common | line, folder, address):
                print(verdict)
                failed |= verdict.startswith("FAIL")
    return int(failed)


if __name__ == "__main__":
    sys.exit(main(Path(sys.argv[1])))
