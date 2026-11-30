"""Move: the entry goes to a new place in the queue. With shuffle on, the built order
stays as it was. A similar entry of autoplay that a person moved is pinned: autoplay
leaves it where it was put. An entry that already left refuses.
In v0.7.0: server.py:1408-1426, server.py:2125-2134.
"""

from dataclasses import dataclass

from ritmelli.kernel import Command, Role, command


@command(roles={Role.PC, Role.PHONE, Role.REMOTE}, example=None)
@dataclass(frozen=True)
class Move(Command):
    """qid is the entry of the queue. to is its new place, from 0, and past either end it
    is that end."""

    qid: str
    to: int
