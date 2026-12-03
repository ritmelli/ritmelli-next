import gc
import io
import json
import sys
from pathlib import Path
from types import SimpleNamespace

import pytest

from ritmelli.features.library.state import Record
from ritmelli.kernel.keeper import Keeper
from ritmelli.transports import mock, run

DISC = {
    "id": "d1",
    "title": "One",
    "duration": 60.0,
    "youtube_id": None,
    "thumb": None,
    "channel": None,
    "added": "2026-01-01T00:00:00",
}


def test_the_mock_freezes_the_shelf_of_its_seed_before_it_serves(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    seed = tmp_path / "seed.json"
    seed.write_text(json.dumps({"library": {"shelf": [DISC]}}), "utf-8")
    tracked: list[Record] = []

    def talk() -> str:
        tracked.extend(each for each in gc.get_objects() if isinstance(each, Record))
        return ""

    monkeypatch.setattr(sys, "stdout", io.StringIO())
    monkeypatch.setattr(sys, "stdin", SimpleNamespace(read=talk))
    assert mock.main(["--seed", str(seed)]) == 0
    assert tracked == []


def test_the_run_mode_freezes_its_keeper_before_it_serves() -> None:
    running = run.served(0)
    try:
        tracked = [each for each in gc.get_objects() if isinstance(each, Keeper)]
    finally:
        running.close()
    assert tracked == []
