"""The level of one's own voice in the headphones. It is saved.
In v0.7.0: voice_mon_vol in POST /api/settings, server.py:2216 and server.py:2222-2223.
"""

from dataclasses import dataclass

from ritmelli.kernel import Command, Role, command


@command(roles={Role.PC, Role.PHONE}, example=None)
@dataclass(frozen=True)
class VoiceMonitorVolume(Command):
    """level is from 0 to 1, and past either end it is that end."""

    level: float
