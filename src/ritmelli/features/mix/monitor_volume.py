"""The volume of the music in the headphones, apart from what the game hears. Past either
end it is that end, and it is saved.
As the mon_vol of POST /api/settings of v0.7.0, server.py:2212-2223."""

from dataclasses import dataclass

from ritmelli.kernel import Command, Role, command


@command(roles={Role.PC, Role.PHONE}, example=None)
@dataclass(frozen=True)
class MonitorVolume(Command):
    """level is the volume from 0 to 1."""

    level: float
