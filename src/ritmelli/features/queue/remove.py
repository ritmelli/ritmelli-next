"""Remove: the entry leaves the queue and the built order of shuffle. A similar entry of
autoplay that a person removed does not come back in this session. An entry that already
left refuses. In v0.7.0: server.py:1358-1365, automatico.py:71-74.
"""

from dataclasses import dataclass

from ritmelli.kernel import Command, Role, command


@command(roles={Role.PC, Role.PHONE, Role.REMOTE}, example=None)
@dataclass(frozen=True)
class Remove(Command):
    """qid is the entry of the queue."""

    qid: str
