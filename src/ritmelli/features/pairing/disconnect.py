"""Disconnect a paired phone: it leaves the list, and its open screen asks for a code
again. A phone that already left refuses.
As in server.py:2501-2505, :2439-2442 and pareamento.py:141-148 of v0.7.0."""

from dataclasses import dataclass

from ritmelli.kernel import Command, Role, command


@command(roles={Role.PC}, example=None)
@dataclass(frozen=True)
class Disconnect(Command):
    """id is the id of the phone, as the pairing lists it."""

    id: str
