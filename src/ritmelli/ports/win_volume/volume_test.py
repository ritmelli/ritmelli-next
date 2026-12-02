import sys
import threading
from collections.abc import Callable
from typing import Any, ClassVar

import pytest

from ritmelli.kernel import Event
from ritmelli.ports.win_volume import com, run
from ritmelli.ports.win_volume.effects import MicVolumeRead, SetMicVolume
from ritmelli.ports.win_volume.run_test import fake_device, fake_enumerator

pytestmark = pytest.mark.skipif(sys.platform != "win32", reason="Windows Core Audio")

FIRST = "Test mic 1"
SECOND = "Test mic 2"
NOWHERE = "Test mic 3"
VOLUME = "{5CDF2C82-841E-4546-9722-0CF74078229A}"
SDK_ORDER = [
    "RegisterControlChangeNotify",
    "UnregisterControlChangeNotify",
    "GetChannelCount",
    "SetMasterVolumeLevel",
    "SetMasterVolumeLevelScalar",
    "GetMasterVolumeLevel",
    "GetMasterVolumeLevelScalar",
]
UNPLUGGED = 0x88890004 - (1 << 32)


def ask(level: float) -> None:
    run.set_mic_volume(SetMicVolume(level), print)


class Mic:
    def __init__(self, level: float) -> None:
        self.level, self.written = level, list[float]()
        self.activated = list[tuple[str, int, int | None]]()
        self.asked_while_read = list[float]()
        self.unplugged = False


class Pc:
    def __init__(
        self, monkeypatch: pytest.MonkeyPatch, levels: dict[str, float]
    ) -> None:
        com.enter_com()
        import comtypes
        from comtypes import IUnknown, ReturnHRESULT

        audio = run.core_audio()
        self.log: list[str] = []
        self.mics = mics = {name: Mic(level) for name, level in levels.items()}

        named = fake_device(audio)

        class Endpoint(named):
            _com_interfaces_: ClassVar[list[Any]] = [
                audio.IMMDevice,
                audio.IPropertyStore,
                audio.IAudioEndpointVolume,
            ]

            def __init__(self, name: str, mic: Mic) -> None:
                named.__init__(self, "", name)
                self.mic = mic

            def Activate(self, iid: Any, context: int, params: int | None) -> Any:
                self.mic.activated.append((str(iid[0]), context, params))
                return self.QueryInterface(IUnknown)

            def SetMasterVolumeLevelScalar(
                self, this: Any, level: float, context: Any
            ) -> None:
                self.mic.level = level
                self.mic.written.append(level)

            def GetMasterVolumeLevelScalar(self) -> float:
                while self.mic.asked_while_read:
                    ask(self.mic.asked_while_read.pop())
                if self.mic.unplugged:
                    raise ReturnHRESULT(UNPLUGGED, "unplugged")
                return self.mic.level

        class Enumerator(fake_enumerator(audio, ())):
            def EnumAudioEndpoints(self, flow: int, mask: int) -> Any:
                listed = mics.items() if flow == run.CAPTURE else ()
                self.found = tuple(Endpoint(name, mic) for name, mic in listed)
                return self.QueryInterface(audio.IMMDeviceCollection)

        def create(clsid: Any, interface: Any) -> Any:
            self.log.append("create")
            return Enumerator().QueryInterface(interface)

        def enter() -> None:
            self.log.append("enter")
            com.enter_com()

        self.alive: Callable[[], int] = Enumerator.alive
        self.order = [m.name for m in audio.IAudioEndpointVolume._methods_]
        monkeypatch.setattr(comtypes, "CoCreateInstance", create)
        monkeypatch.setattr(run, "enter_com", enter)
        monkeypatch.setattr(run, "_asked", None)

    def laps(
        self, monkeypatch: pytest.MonkeyPatch, *before: Callable[[], object]
    ) -> list[float | None]:
        waits: list[float | None] = []

        class Paced(threading.Event):
            def wait(self, timeout: float | None = None) -> bool:
                waits.append(timeout)
                if len(waits) <= len(before):
                    before[len(waits) - 1]()
                return len(waits) > len(before) and super().wait()

        monkeypatch.setattr(run, "Event", Paced)
        return waits


def test_the_volume_of_a_name_no_microphone_has_is_none(
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    pc = Pc(monkeypatch, {FIRST: 0.5, SECOND: 0.75})
    assert (run.volume(SECOND), run.volume(NOWHERE)) == (0.75, None)
    assert pc.mics[SECOND].activated == [(VOLUME, 23, None)]
    assert (pc.log, pc.alive()) == (["enter", "create"] * 2, 0)
    assert pc.order == SDK_ORDER


def test_set_volume_writes_the_microphone_of_the_name_only(
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    pc = Pc(monkeypatch, {FIRST: 0.5, SECOND: 0.75})
    run.set_volume(SECOND, 0.25)
    run.set_volume(NOWHERE, 0.625)
    levels = {name: mic.level for name, mic in pc.mics.items()}
    assert (levels, pc.log, pc.alive()) == (
        {FIRST: 0.5, SECOND: 0.25},
        ["enter", "create"] * 2,
        0,
    )


def test_each_lap_waits_0_3_s_and_posts_the_first_level_and_each_change_only(
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    pc = Pc(monkeypatch, {FIRST: 0.5})
    mic, posted = pc.mics[FIRST], list[Event]()
    waits = pc.laps(
        monkeypatch, lambda: None, lambda: setattr(mic, "level", 0.375), lambda: None
    )
    run.start_volume(lambda: FIRST, posted.append)()
    assert posted == [MicVolumeRead(0.5), MicVolumeRead(0.375)]
    assert (waits, pc.log, mic.written) == ([0.3] * 4, ["enter", "create"], [])


def test_the_last_level_asked_is_written_and_posted_once_read_back(
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    pc = Pc(monkeypatch, {FIRST: 0.5})
    mic, posted = pc.mics[FIRST], list[Event]()
    pc.laps(
        monkeypatch,
        lambda: None,
        lambda: (ask(0.75), ask(0.25)),
        lambda: ask(0.25),
        lambda: (ask(0.75), mic.asked_while_read.append(0.625)),
        lambda: None,
    )
    run.start_volume(lambda: FIRST, posted.append)()
    reads = [MicVolumeRead(level) for level in (0.5, 0.25, 0.625)]
    assert (posted, mic.written) == (reads, [0.25, 0.25, 0.75, 0.625])


def test_a_mic_that_fails_is_looked_up_again_and_no_pointer_outlives_the_thread(
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    pc = Pc(monkeypatch, {FIRST: 0.5, SECOND: 0.375})
    first, active = pc.mics[FIRST], list[str | None]([None])
    pc.laps(
        monkeypatch,
        lambda: None,
        lambda: (active.append(FIRST), setattr(first, "unplugged", True)),
        lambda: setattr(first, "unplugged", False),
        lambda: active.append(SECOND),
        lambda: (active.append(None), ask(0.25)),
        lambda: active.append(FIRST),
    )
    posted, before = list[Event](), set(threading.enumerate())
    stop = run.start_volume(lambda: active[-1], posted.append)
    [thread] = set(threading.enumerate()) - before
    stop()
    reads = [MicVolumeRead(level) for level in (0.5, 0.375, 0.5)]
    written = [mic.written for mic in pc.mics.values()]
    assert (posted, written, thread.daemon, thread.is_alive()) == (
        reads,
        [[], []],
        True,
        False,
    )
    assert (pc.log, pc.alive()) == (["enter", *["create"] * 4], 0)
