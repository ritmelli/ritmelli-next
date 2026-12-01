"""Show the pairing on the pc: the address of the app on the home network, the code, how
long it is still good for, and the paired phones. With an address a phone can reach, a
code that ran out or was used gives way to a new one here, so this changes the state;
without one, there is no code. A burned code does not come back.
As `server.py:2479-2494` of `v0.7.0` and `pareamento.py:95-102` of `v0.7.0`."""

from dataclasses import dataclass

from ritmelli.kernel import Command, Role, command


@command(roles={Role.PC}, example=None)
@dataclass(frozen=True)
class ShowPairing(Command):
    """path is the path of the screen that asks, / or /t/<name>/, so the QR code opens the
    same screen on the phone. Any other path counts as /."""

    path: str
