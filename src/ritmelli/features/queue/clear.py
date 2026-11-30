"""Clear: the queue and the built order of shuffle empty. The similar entries of autoplay
that were in it do not come back in this session. In v0.7.0: server.py:1402-1406.
"""

from dataclasses import dataclass

from ritmelli.kernel import Command, Role, command


@command(roles={Role.PC, Role.PHONE}, example=None)
@dataclass(frozen=True)
class Clear(Command): ...
