"""Previous: past 3 s of the track, or with an empty history, the track starts over.
Otherwise the last track of the history goes on the deck, and the track that leaves the
deck goes to the top of the queue. An empty deck and an empty history refuse. Every role
keeps the same rule. In v0.7.0: server.py:1198-1218, server.py:2152-2157.
"""

from dataclasses import dataclass

from ritmelli.kernel import Command, Role, command


@command(roles={Role.PC, Role.PHONE, Role.REMOTE}, example=None)
@dataclass(frozen=True)
class Previous(Command): ...
