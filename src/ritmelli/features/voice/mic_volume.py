"""The voice level: the level of the microphone in use, in the sound settings of
Windows. Windows keeps it, so the app saves nothing, and a change made in Windows
shows here.
See the mic_vol of POST /api/settings in `server.py:2224-2225` of `v0.7.0` and
`engine.py:1586-1596` of `v0.7.0`.
"""

from dataclasses import dataclass

from ritmelli.kernel import Command, Role, command


@command(roles={Role.PC, Role.PHONE}, example=None)
@dataclass(frozen=True)
class MicVolume(Command):
    """level is from 0 to 1, and past either end it is that end."""

    level: float
