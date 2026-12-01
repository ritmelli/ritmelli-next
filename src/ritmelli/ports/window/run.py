import ctypes
import webbrowser
from threading import Event

import webview

from ritmelli.kernel import Emit, runs
from ritmelli.ports.window.effects import (
    CloseWindow,
    RaiseWindow,
    WindowMissing,
    WindowRaised,
)

CLIENTS = r"SOFTWARE\Microsoft\EdgeUpdate\Clients"
WOW64_CLIENTS = r"SOFTWARE\WOW6432Node\Microsoft\EdgeUpdate\Clients"
WEBVIEW2 = (
    "{F3017226-FE2A-4295-8BDF-00C3A9A7E4C5}",
    "{2CD8A007-E189-409D-A2C8-9AF4EF3C72AA}",
    "{0D50BFEC-CD6A-4F9A-964C-C7416E3ACB10}",
    "{65C35B14-6C1D-4122-AC46-7148CC9D6497}",
)

windows: list[webview.Window] = []
close_asked = Event()


def _webview2() -> bool:
    import winreg

    def version(root: int, key: str) -> str:
        try:
            with winreg.OpenKey(root, key) as found:
                return winreg.QueryValueEx(found, "pv")[0]
        except OSError:
            return ""

    places = (
        (winreg.HKEY_LOCAL_MACHINE, WOW64_CLIENTS),
        (winreg.HKEY_LOCAL_MACHINE, CLIENTS),
        (winreg.HKEY_CURRENT_USER, CLIENTS),
    )
    versions = (
        version(root, rf"{key}\{client}") for root, key in places for client in WEBVIEW2
    )
    return any(pv.strip("0.") for pv in versions)


def show(url: str, title: str, /) -> None:
    if not _webview2():
        webbrowser.open(url)
        close_asked.wait()
        return
    window = webview.create_window(title, url, maximized=True)
    window.events.shown += lambda: windows.append(window)
    window.events.closed += windows.clear
    webview.start(gui="edgechromium", private_mode=True)


@runs(RaiseWindow, rail="general")
def raise_window(effect: RaiseWindow, emit: Emit, /) -> None:
    if not windows:
        emit(WindowMissing(effect, "no window"))
        return
    window = windows[0]
    window.restore()
    window.show()
    user32 = ctypes.WinDLL("user32")
    user32.SetForegroundWindow(ctypes.c_void_p(window.native.Handle.ToInt64()))
    emit(WindowRaised(effect))


@runs(CloseWindow, rail="general")
def close_window(_effect: CloseWindow, _emit: Emit, /) -> None:
    for window in windows:
        window.destroy()
    close_asked.set()
