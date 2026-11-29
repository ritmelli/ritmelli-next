import sys
import types
from collections.abc import Callable
from typing import NoReturn

import pytest

PROGRAMS = (
    "ritmelli.machine.tasks.run",
    "ritmelli.machine.filter_dll.run",
    "ritmelli.machine.processes.launch",
)
REGISTRY_WRITES = (
    "winreg.CreateKeyEx",
    "winreg.SetValueEx",
    "winreg.DeleteValue",
    "winreg.DeleteKey",
)
SOUNDDEVICE = ("query_hostapis", "query_devices", "RawInputStream", "RawOutputStream")


def pytest_sessionfinish(session: pytest.Session, exitstatus: int) -> None:
    if exitstatus == pytest.ExitCode.NO_TESTS_COLLECTED:
        session.exitstatus = pytest.ExitCode.OK


def guard(port: str, fake: str) -> Callable[..., NoReturn]:
    def reached(*_: object, **__: object) -> NoReturn:
        pytest.fail(f"{port} acts on this PC. Fake it in the test: {fake}")

    return reached


@pytest.fixture
def real_registry() -> None:
    pass


@pytest.fixture(autouse=True)
def no_real_effect(
    request: pytest.FixtureRequest, monkeypatch: pytest.MonkeyPatch
) -> None:
    ports = list(PROGRAMS)
    if sys.platform == "win32" and "real_registry" not in request.fixturenames:
        ports += REGISTRY_WRITES
    for port in ports:
        monkeypatch.setattr(port, guard(port, f'monkeypatch.setattr("{port}", fake)'))
    fake = 'monkeypatch.setitem(sys.modules, "sounddevice", fake)'
    sound = {name: guard(f"sounddevice.{name}", fake) for name in SOUNDDEVICE}
    monkeypatch.setitem(sys.modules, "sounddevice", types.SimpleNamespace(**sound))
