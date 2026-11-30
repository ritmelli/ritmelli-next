"""Seek: the record on the deck plays from another second of it. As
`server.py:2189-2195` of v0.7.0."""

from dataclasses import dataclass

from ritmelli.kernel import Command, Role, command


@command(roles={Role.PC, Role.PHONE}, example=None)
@dataclass(frozen=True)
class Seek(Command):
    """seconds is where it plays from, from 0 up to its length."""

    seconds: float
