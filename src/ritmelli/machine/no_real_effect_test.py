import sys

import pytest

pytest_plugins = ("pytester",)
pytestmark = pytest.mark.skipif(sys.platform != "win32", reason="the Windows registry")

PORTS = (
    "ritmelli.machine.tasks.run",
    "ritmelli.machine.filter_dll.run",
    "ritmelli.machine.processes.launch",
    "winreg.SetValueEx",
    "sounddevice.query_hostapis",
)


@pytest.mark.parametrize("port", PORTS)
def test_a_port_reached_with_no_fake_fails_the_test(
    port: str, pytester: pytest.Pytester, request: pytest.FixtureRequest
) -> None:
    module, name = port.rsplit(".", 1)
    root = request.config.rootpath / "conftest.py"
    pytester.makeconftest(root.read_text(encoding="utf-8"))
    pytester.makepyfile(
        "import contextlib, importlib\n"
        "def test_caught():\n"
        "    with contextlib.suppress(Exception):\n"
        f"        importlib.import_module({module!r}).{name}(0)\n"
    )
    result = pytester.runpytest_inprocess()
    result.assert_outcomes(passed=1, errors=1)
    result.stdout.fnmatch_lines([f"*Failed: {port} acts on this PC*"])
