import ctypes
import sys
import threading
import webbrowser
from collections.abc import Callable
from contextlib import nullcontext
from queue import SimpleQueue
from types import ModuleType, SimpleNamespace
from typing import Self

import pytest
import webview

from ritmelli.kernel import Event
from ritmelli.ports.window import run
from ritmelli.ports.window.effects import (
    CloseWindow,
    RaiseWindow,
    WindowMissing,
    WindowRaised,
)

URL = "http://127.0.0.1:1234/"
HWND = 0x10E2A
CLIENTS = r"SOFTWARE\Microsoft\EdgeUpdate\Clients"
WOW64 = r"SOFTWARE\WOW6432Node\Microsoft\EdgeUpdate\Clients"
CHANNELS = (
    "{F3017226-FE2A-4295-8BDF-00C3A9A7E4C5}",
    "{2CD8A007-E189-409D-A2C8-9AF4EF3C72AA}",
    "{0D50BFEC-CD6A-4F9A-964C-C7416E3ACB10}",
    "{65C35B14-6C1D-4122-AC46-7148CC9D6497}",
)


class Registry(ModuleType):
    HKEY_LOCAL_MACHINE = "HKLM"
    HKEY_CURRENT_USER = "HKCU"

    def __init__(self, versions: dict[str, str]) -> None:
        super().__init__("winreg")
        self.versions = versions
        self.opened: list[str] = []

    def OpenKey(self, root: str, key: str) -> nullcontext[str]:
        self.opened.append(rf"{root}\{key}")
        if self.opened[-1] not in self.versions:
            raise FileNotFoundError(self.opened[-1])
        return nullcontext(self.opened[-1])

    def QueryValueEx(self, key: str, name: str) -> tuple[str, int]:
        if name != "pv":
            raise FileNotFoundError(name)
        return self.versions[key], 1


class Waiting(threading.Event):
    def __init__(self) -> None:
        super().__init__()
        self.entered: SimpleQueue[bool] = SimpleQueue()

    def wait(self, timeout: float | None = None) -> bool:
        self.entered.put(True)
        return super().wait(timeout)


class Fired:
    def __init__(self) -> None:
        self.handlers: list[Callable[[], object]] = []

    def __iadd__(self, handler: Callable[[], object]) -> Self:
        self.handlers.append(handler)
        return self

    def set(self) -> None:
        for handler in self.handlers:
            handler()


class Window:
    def __init__(self, done: list[object]) -> None:
        self.events = SimpleNamespace(shown=Fired(), closed=Fired())
        self.native = SimpleNamespace(Handle=SimpleNamespace(ToInt64=lambda: HWND))
        self.done = done

    def restore(self) -> None:
        self.done.append("restore")

    def show(self) -> None:
        self.done.append("show")

    def destroy(self) -> None:
        self.done.append("destroy")
        self.events.closed.set()


def lived(
    monkeypatch: pytest.MonkeyPatch, life: Callable[[Window], None]
) -> list[object]:
    done: list[object] = []
    window = Window(done)

    def create_window(title: str, url: str, *, maximized: bool) -> Window:
        done.append((title, url, maximized))
        return window

    def start(**options: object) -> None:
        done.append(options)
        life(window)

    def no_browser(url: str) -> bool:
        raise AssertionError(f"the browser opened {url}")

    class User32:
        def __init__(self, name: str) -> None:
            done.append(name)

        def SetForegroundWindow(self, hwnd: ctypes.c_void_p) -> None:
            done.append(hwnd.value)

    canary = rf"HKCU\{CLIENTS}\{CHANNELS[3]}"
    monkeypatch.setitem(sys.modules, "winreg", Registry({canary: "120.0.2210.91"}))
    monkeypatch.setattr(webview, "create_window", create_window)
    monkeypatch.setattr(webview, "start", start)
    monkeypatch.setattr(webbrowser, "open", no_browser)
    monkeypatch.setattr(ctypes, "WinDLL", User32, raising=False)
    monkeypatch.setattr(run, "windows", [])
    monkeypatch.setattr(run, "close_asked", threading.Event())
    run.show(URL, "Ritmelli")
    return done


def test_with_no_webview2_the_browser_opens_and_show_waits_for_close_window(
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    registry = Registry({rf"HKLM\{WOW64}\{CHANNELS[0]}": "0.0.0.0"})
    opened: SimpleQueue[str] = SimpleQueue()
    created: list[object] = []
    waiting = Waiting()
    events: list[Event] = []

    def create_window(*args: object, **_: object) -> None:
        created.append(args)

    monkeypatch.setitem(sys.modules, "winreg", registry)
    monkeypatch.setattr(webbrowser, "open", opened.put)
    monkeypatch.setattr(webview, "create_window", create_window)
    monkeypatch.setattr(run, "windows", [])
    monkeypatch.setattr(run, "close_asked", waiting)
    shown = threading.Thread(target=run.show, args=(URL, "Ritmelli"), daemon=True)
    shown.start()
    assert opened.get(timeout=1) == URL
    assert waiting.entered.get(timeout=1) and shown.is_alive()
    run.close_window(CloseWindow(), events.append)
    shown.join(1)
    assert not shown.is_alive() and created == events == []
    places = (f"HKLM\\{WOW64}", f"HKLM\\{CLIENTS}", f"HKCU\\{CLIENTS}")
    assert registry.opened == [rf"{p}\{c}" for p in places for c in CHANNELS]


def test_with_no_window_shown_raise_window_says_it_is_missing(
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    monkeypatch.setattr(run, "windows", [])
    asked = RaiseWindow()
    events: list[Event] = []
    run.raise_window(asked, events.append)
    assert events == [WindowMissing(asked, "no window")]


def test_with_webview2_one_maximized_private_window_lives_until_close_window(
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    events: list[Event] = []

    def life(window: Window) -> None:
        window.events.shown.set()
        run.close_window(CloseWindow(), events.append)
        window.done.append(list(run.windows))

    assert lived(monkeypatch, life) == [
        ("Ritmelli", URL, True),
        {"gui": "edgechromium", "private_mode": True},
        "destroy",
        [],
    ]


def test_only_a_shown_window_comes_to_the_front_by_its_handle(
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    asked = (RaiseWindow(), RaiseWindow(), RaiseWindow())
    events: list[Event] = []

    def life(window: Window) -> None:
        run.raise_window(asked[0], events.append)
        window.events.shown.set()
        run.raise_window(asked[1], events.append)
        window.events.closed.set()
        run.raise_window(asked[2], events.append)

    assert lived(monkeypatch, life)[2:] == ["restore", "show", "user32", HWND]
    assert events == [
        WindowMissing(asked[0], "no window"),
        WindowRaised(asked[1]),
        WindowMissing(asked[2], "no window"),
    ]
