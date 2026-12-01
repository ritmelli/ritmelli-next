"""List the microphones and the outputs connected now, read again on each call, with the
filter on the microphone in use. It changes nothing.
See the GET /api/devices in `server.py:2309-2321` of `v0.7.0` and
`engine.py:650-660` of `v0.7.0`.
"""

from dataclasses import dataclass

from ritmelli.kernel import Command, Role, command


@command(roles={Role.PC, Role.PHONE}, example=None)
@dataclass(frozen=True)
class ListDevices(Command): ...
