"""A new pairing code in place of the one the pc shows, also when that one is burned.
As in server.py:2496-2499 and pareamento.py:91-93 and :104-105 of v0.7.0."""

from dataclasses import dataclass

from ritmelli.kernel import Command, Role, command


@command(roles={Role.PC}, example=None)
@dataclass(frozen=True)
class NewCode(Command): ...
