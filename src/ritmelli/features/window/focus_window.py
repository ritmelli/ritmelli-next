"""Bring the window to the front, restored when it was minimized. A second start of the
app asks for it. As `server.py:2375-2380` of `v0.7.0`."""

from dataclasses import dataclass

from ritmelli.kernel import Command, Role, command


@command(roles={Role.PC}, example=None)
@dataclass(frozen=True)
class FocusWindow(Command): ...
