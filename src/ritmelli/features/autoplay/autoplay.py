"""Autoplay: while it is on, the queue never runs out: the similar tracks of the last
record a person chose sit at its end. Off takes the similar entries out of the queue.
It is saved, and a new install starts with it on.
In v0.7.0: automatico.py:76-83, server.py:588-589, server.py:2240-2242.
"""

from dataclasses import dataclass

from ritmelli.kernel import Command, Role, command


@command(roles={Role.PC, Role.PHONE}, example=None)
@dataclass(frozen=True)
class Autoplay(Command):
    """on turns autoplay on when true and off when false."""

    on: bool
