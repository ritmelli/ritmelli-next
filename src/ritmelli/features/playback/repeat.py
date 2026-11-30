"""Repeat: the record on the deck plays again each time it ends. Turned on at its end,
it plays again now. It is not saved. As `server.py:2236-2237` of v0.7.0."""

from dataclasses import dataclass

from ritmelli.kernel import Command, Role, command


@command(roles={Role.PC, Role.PHONE}, example=None)
@dataclass(frozen=True)
class Repeat(Command):
    """on turns repeat on or off."""

    on: bool
