"""Choose the microphone and the headphones. The sound opens again on them, and both are
saved. Only a device the call names must be connected. When it does not open, the call
refuses and the devices from before come back.
See the POST /api/devices in `server.py:2323-2336` of `v0.7.0` and
`engine.py:1628-1649` of `v0.7.0`.
"""

from dataclasses import dataclass

from ritmelli.kernel import Command, Role, command


@command(roles={Role.PC, Role.PHONE}, example=None)
@dataclass(frozen=True)
class ChooseDevices(Command):
    """mic is the name of a microphone, or default for the one Windows uses.
    headphones is the name of an output, default for the one Windows uses, or empty for
    none. A device left out stays as it is."""

    mic: str | None = None
    headphones: str | None = None
