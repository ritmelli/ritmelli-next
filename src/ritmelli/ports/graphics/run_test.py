import ctypes
import os
import sys

import pytest

from ritmelli.ports.graphics import run
from ritmelli.ports.graphics.run import adapters, cards, real

NVIDIA = 0x10DE
MICROSOFT = 0x1414
BASIC_RENDER_DRIVER = "Microsoft Basic Render Driver"
windows = pytest.mark.skipif(sys.platform != "win32", reason="DXGI")
runner = pytest.mark.skipif(
    os.environ.get("GITHUB_ACTIONS") != "true", reason="a machine with no card"
)


def test_a_card_has_no_software_flag_and_is_no_adapter_of_windows_itself() -> None:
    listed = [(0, NVIDIA), (1, NVIDIA), (2, NVIDIA), (0, MICROSOFT)]
    found = [real(flags, vendor) for flags, vendor in listed]
    assert found == [True, True, False, False]


@windows
def test_the_cards_leave_out_the_basic_render_driver_of_windows() -> None:
    listed = [(name, vendor) for name, _, vendor in adapters()]
    assert (BASIC_RENDER_DRIVER, MICROSOFT) in listed
    assert BASIC_RENDER_DRIVER not in cards()


@windows
def test_the_factory_and_each_adapter_are_released_after_their_last_call(
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    asked: list[tuple[int | None, int]] = []
    method = run.method

    def recorded(com: ctypes.c_void_p, slot: int) -> int:
        asked.append((com.value, slot))
        return method(com, slot)

    monkeypatch.setattr(run, "method", recorded)
    found = adapters()
    factory = asked[0][0]
    each = [(True, 12), (False, 10), (False, 2)]
    assert [(com == factory, slot) for com, slot in asked] == [
        *each * len(found),
        (True, 12),
        (True, 2),
    ]


@windows
@runner
def test_the_runner_has_no_card() -> None:
    assert cards() == []
