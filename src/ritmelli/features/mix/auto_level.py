"""The automatic volume: by the measure of each track, a loud one goes down to one
loudness and a quiet one goes up to it, by 9 dB at most, and the gain moves in a ramp.
It is on in a new install, and it is saved.
As the volume_auto of POST /api/settings of v0.7.0, server.py:2226-2228."""

from dataclasses import dataclass

from ritmelli.kernel import Command, Role, command


@command(roles={Role.PC, Role.PHONE}, example=None)
@dataclass(frozen=True)
class AutoLevel(Command):
    """on is whether the automatic volume is on."""

    on: bool
