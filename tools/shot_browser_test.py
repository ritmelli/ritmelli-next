from pathlib import Path

import pytest
import shot
import shot_test
from shot_test import FITS, READY, options, shoot

FLAT = {FITS: {"width": 1366, "height": 768, "past": ""}}
LOUD = """import sys, time
sys.stderr.write("DevTools listening on ws://127.0.0.1:{}/x\\n")
sys.stderr.flush()
sys.stderr.buffer.write(bytes(1 << 20))
sys.stderr.flush()
open(SPOKE, "w").close()
time.sleep(30)"""


@pytest.mark.timeout(10)
def test_a_browser_that_writes_more_than_its_pipe_holds_after_its_address_is_read(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch, capsys: pytest.CaptureFixture[str]
) -> None:
    spoke = tmp_path / "spoke"
    monkeypatch.setattr(shot_test, "UP", LOUD.replace("SPOKE", repr(str(spoke))))
    monkeypatch.setattr(shot, "READY", 3.0)
    answers = {READY: spoke.exists} | FLAT
    code, _, _ = shoot(monkeypatch, answers, options(tmp_path, "1366x768"), None)
    said = "PASS browser\nPASS ready\nPASS fits 1366x768\n"
    assert (code, capsys.readouterr().out) == (0, said)
