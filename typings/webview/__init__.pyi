from collections.abc import Callable
from typing import Self

class Event:
    def __iadd__(self, handler: Callable[[], object], /) -> Self: ...

class Events:
    shown: Event
    closed: Event

class IntPtr:
    def ToInt64(self) -> int: ...

class Form:
    Handle: IntPtr

class Window:
    events: Events
    native: Form
    def restore(self) -> None: ...
    def show(self) -> None: ...
    def destroy(self) -> None: ...

def create_window(title: str, url: str, *, maximized: bool) -> Window: ...
def start(*, gui: str, private_mode: bool) -> None: ...
