import sys

import pytest

from ritmelli.machine import mic_check
from ritmelli.machine.mic_check_test import MIC, UMC_IN, UMC_OUT, Sd
from ritmelli.machine.mic_slots_test import Registry


def test_the_silent_devices_recorded_are_read_back_and_none_without_a_record(
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    monkeypatch.setattr(mic_check, "winreg", Registry(), raising=False)
    before = mic_check.recorded()
    mic_check.record([UMC_IN, UMC_OUT])
    assert (before, mic_check.recorded()) == ([], [UMC_IN, UMC_OUT])


def test_a_check_by_name_opens_only_the_devices_named(
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    found = Sd((UMC_IN, 2, 0, "gives"), (MIC, 2, 0, "gives"))
    monkeypatch.setitem(sys.modules, "sounddevice", found)
    checked = {"checked": [UMC_IN], "silent": [], "failed": []}
    assert mic_check.run([UMC_IN]) == checked
