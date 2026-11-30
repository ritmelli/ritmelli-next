"""Dismiss the welcome, and it never shows again. Until then it shows on the pc while
the shelf is empty. As `server.py:2343-2346` of v0.7.0."""

from dataclasses import dataclass

from ritmelli.kernel import Command, Role, command


@command(roles={Role.PC}, example=None)
@dataclass(frozen=True)
class DismissWelcome(Command): ...
