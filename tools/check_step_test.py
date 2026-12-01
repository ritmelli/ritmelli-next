import sys
from pathlib import Path

import check
import pytest

SEEN = """import sys
import time
from pathlib import Path

print("caught", file=sys.stderr, flush=True)
shown = Path(sys.argv[1])
end = time.monotonic() + 1
while not shown.read_bytes() and time.monotonic() < end:
    time.sleep(0.01)
print("seen" if shown.read_bytes() else "unseen")
sys.exit(3)
"""


@pytest.mark.timeout(5)
def test_each_line_of_a_step_shows_while_the_step_still_runs(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    shown = tmp_path / "shown"
    with shown.open("w", encoding="utf-8") as out:
        monkeypatch.setattr(sys, "stdout", out)
        done = check.echoed(tmp_path, [sys.executable, "-c", SEEN, "shown"])
    lines = [b"caught", b"seen"]
    read = (done.returncode, done.stdout.splitlines(), shown.read_bytes().splitlines())
    assert read == (3, lines, lines)
