"""Pair a phone: the code the pc shows, typed on the phone, gives the phone a key in a
cookie. A code is good once, for 5 minutes. The fifth wrong code burns it, and only the
pc makes another. As in server.py:2461-2477 and pareamento.py:107-125 of v0.7.0."""

from dataclasses import dataclass

from ritmelli.kernel import Command, Role, command


@command(roles={Role.PC, Role.PHONE, Role.PUBLIC}, example=None)
@dataclass(frozen=True)
class Pair(Command):
    """code is the six digits the pc shows.
    A character other than 0 to 9 does not count, so 482 913 is good.
    device is the User-Agent of the phone's browser, which names the phone on the pc."""

    code: str
    device: str = ""
