"""Stop: the record leaves the deck for the history, and the shelf keeps where it
stopped. Repeat turns off, the error clears and the quick sounds go silent. As
`server.py:2184-2187` of v0.7.0."""

from dataclasses import dataclass

from ritmelli.kernel import Command, Role, command


@command(roles={Role.PC, Role.PHONE}, example=None)
@dataclass(frozen=True)
class Stop(Command): ...
