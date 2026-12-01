"""Show the pairing on the pc: the address of the app on the home network, the code and
its QR code. Without that address there is no code. A code that ran out or was used
gives way to a new one here; a burned code does not come back.
As `server.py:2479-2494` of `v0.7.0` and `pareamento.py:95-102` of `v0.7.0`."""

from dataclasses import dataclass

from ritmelli.features.pairing.ops.shown import Pairing, shown
from ritmelli.features.pairing.state import PairingState
from ritmelli.kernel import Command, Outcome, Role, State, command
from ritmelli.ports.secret.effects import Draw


@command(roles={Role.PC}, example={"path": "/"})
@dataclass(frozen=True)
class ShowPairing(Command):
    """path is the path of the screen that asks. The app has one screen, so the path
    changes nothing."""

    path: str

    def apply(self, state: State, /) -> Outcome[Pairing]:
        pairing = state[PairingState]
        if pairing.home_url is None or pairing.code is not None or pairing.burned:
            return Outcome(state, result=shown(pairing))
        return Outcome(state, reply_on=Draw("code", "", lane="pairing.draw"))
