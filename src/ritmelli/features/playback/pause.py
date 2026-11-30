"""Pause the deck and silence the quick sounds on top of it, and the shelf keeps where
the record stopped. As `server.py:2169-2172` of v0.7.0."""

from dataclasses import dataclass

from ritmelli.kernel import Command, Role, command


@command(roles={Role.PC, Role.PHONE, Role.REMOTE}, example=None)
@dataclass(frozen=True)
class Pause(Command): ...
