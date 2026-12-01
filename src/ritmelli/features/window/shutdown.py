"""Shut the app down, as closing its window does: the shelf keeps where the record
stopped, and the event streams end. Only the pc, since only the pc turns it back on. As
`server.py:2360-2372` of `v0.7.0`."""

from dataclasses import dataclass

from ritmelli.kernel import Command, Role, command


@command(roles={Role.PC}, example=None)
@dataclass(frozen=True)
class Shutdown(Command): ...
