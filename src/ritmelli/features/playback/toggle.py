"""Toggle: a deck that plays or loads pauses as pause does, and any other resumes as
resume does. Two toggles in a row pause and resume. As `server.py:2179-2182` of v0.7.0."""

from dataclasses import dataclass

from ritmelli.kernel import Command, Role, command


@command(roles={Role.PC, Role.PHONE}, example=None)
@dataclass(frozen=True)
class Toggle(Command): ...
