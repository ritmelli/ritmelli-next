"""A new pairing code in place of the one the pc shows, also when that one is burned.
As `server.py:2496-2499` of `v0.7.0`, `pareamento.py:91-93` of `v0.7.0` and
`pareamento.py:104-105` of `v0.7.0`."""

from dataclasses import dataclass

from ritmelli.kernel import Command, Role, command


@command(roles={Role.PC}, example=None)
@dataclass(frozen=True)
class NewCode(Command): ...
