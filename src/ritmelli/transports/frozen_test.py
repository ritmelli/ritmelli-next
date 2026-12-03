import gc
import sys
from types import SimpleNamespace

import pytest

from ritmelli.kernel.keeper import Keeper
from ritmelli.transports import mock, run


def test_the_mock_freezes_its_keeper_before_it_serves(
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    tracked: list[Keeper] = []

    def talk() -> str:
        tracked.extend(each for each in gc.get_objects() if isinstance(each, Keeper))
        return ""

    monkeypatch.setattr(sys, "stdin", SimpleNamespace(read=talk))
    assert mock.main([]) == 0
    assert tracked == []


def test_the_run_mode_freezes_its_keeper_before_it_serves() -> None:
    running = run.served(0)
    try:
        tracked = [each for each in gc.get_objects() if isinstance(each, Keeper)]
    finally:
        running.close()
    assert tracked == []
