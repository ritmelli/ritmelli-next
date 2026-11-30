"""Lower the music the game hears for a while, as when someone talks over it. Nothing is
saved: the music comes back by itself when the time ends. A new duck replaces the one
before, and zero in db or in ms ends it.
As the POST /api/abaixa of v0.7.0, server.py:2255-2265."""

from dataclasses import dataclass

from ritmelli.kernel import Command, Role, command


@command(roles={Role.PC, Role.REMOTE}, example=None)
@dataclass(frozen=True)
class Duck(Command):
    """db is how much lower the music goes, from 0 to 40 dB.
    ms is for how long, a whole number from 0 to 30000."""

    db: float
    ms: int
