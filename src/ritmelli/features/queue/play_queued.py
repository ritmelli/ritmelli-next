"""Play queued: the entry leaves the queue and goes on the deck now, and the track that
leaves the deck goes to the history. An entry that already left refuses, and a broken
one leaves the queue. In v0.7.0: comandos.py:195-207, server.py:2136-2141.
"""

from dataclasses import dataclass

from ritmelli.kernel import Command, Role, command


@command(roles={Role.PC, Role.PHONE, Role.REMOTE}, example=None)
@dataclass(frozen=True)
class PlayQueued(Command):
    """qid is the entry of the queue."""

    qid: str
