"""Resume the paused deck. A record that reached its end plays again from 0. As
`server.py:2174-2177` of v0.7.0."""

from dataclasses import dataclass

from ritmelli.kernel import Command, Role, command


@command(roles={Role.PC, Role.PHONE, Role.REMOTE}, example=None)
@dataclass(frozen=True)
class Resume(Command): ...
