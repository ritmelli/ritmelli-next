import importlib
import re
import sys

import pytest

pytestmark = pytest.mark.skipif(sys.platform != "win32", reason="the Windows registry")

PORTS = (
    "ritmelli.machine.tasks.run",
    "ritmelli.machine.filter_dll.run",
    "ritmelli.machine.processes.launch",
    "winreg.SetValueEx",
    "sounddevice.query_hostapis",
)


@pytest.mark.parametrize("port", PORTS)
def test_a_port_reached_with_no_fake_fails_the_test(port: str) -> None:
    module, name = port.rsplit(".", 1)
    with pytest.raises(pytest.fail.Exception, match=re.escape(f"{port} acts on")):
        getattr(importlib.import_module(module), name)(0)
