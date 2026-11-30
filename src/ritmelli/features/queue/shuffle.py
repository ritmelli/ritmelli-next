"""Shuffle: on keeps the built order and shuffles the entries a person put in the queue;
the similar entries of autoplay stay at the end, in their order. Off puts the built order
back, without the entries that left. It is not saved. In v0.7.0: server.py:1298-1314.
"""

from dataclasses import dataclass

from ritmelli.kernel import Command, Role, command


@command(roles={Role.PC, Role.PHONE}, example=None)
@dataclass(frozen=True)
class Shuffle(Command):
    """on turns shuffle on when true and off when false."""

    on: bool
