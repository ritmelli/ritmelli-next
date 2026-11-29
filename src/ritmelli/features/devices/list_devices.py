"""List the microphones and the outputs connected now, read again on each call, with the
filter on the microphone in use. It changes nothing.
In v0.7.0: GET /api/devices, server.py:2309-2321 and engine.py:650-660.
"""

from dataclasses import dataclass

from ritmelli.kernel import Command, Role, command


@command(roles={Role.PC, Role.PHONE}, example=None)
@dataclass(frozen=True)
class ListDevices(Command): ...
