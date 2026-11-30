"""Hear the music in the headphones, or not. It is saved.
As the monitor_on of POST /api/settings of v0.7.0, server.py:2226-2228."""

from dataclasses import dataclass

from ritmelli.kernel import Command, Role, command


@command(roles={Role.PC, Role.PHONE}, example=None)
@dataclass(frozen=True)
class Monitor(Command):
    """on is whether the music plays in the headphones."""

    on: bool
