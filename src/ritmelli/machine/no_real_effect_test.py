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
def test_a_port_reached_with_no_fake_fails_the_test(
    port: str, no_real_effect: list[str]
) -> None:
    module, name = port.rsplit(".", 1)
    with pytest.raises(RuntimeError, match=re.escape(f"{port} acts on")) as reached:
        getattr(importlib.import_module(module), name)(0)
    assert no_real_effect == [str(reached.value)]
    no_real_effect.clear()
