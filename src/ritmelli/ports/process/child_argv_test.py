import sys

import pytest

from ritmelli.ports.process.child import app_argv


def test_the_app_starts_itself_by_its_module_or_by_its_exe(
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    module = app_argv("--analyze")
    monkeypatch.setattr(sys, "frozen", True, raising=False)
    exe = app_argv("--analyze")
    assert (module, exe) == (
        [sys.executable, "-m", "ritmelli.app", "--analyze"],
        [sys.executable, "--analyze"],
    )
