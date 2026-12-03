"""Pair a phone: the code the pc shows, typed on the phone, gives the phone a key in a
cookie, and the phone stays paired, also after a restart, until the pc disconnects it.
A code is good once, for 5 minutes. The fifth wrong code burns it, and only the pc
makes another. As `server.py:2461-2477` of `v0.7.0` and
`pareamento.py:107-125` of `v0.7.0`."""

import hmac
import re
from dataclasses import dataclass, replace

from ritmelli.features.pairing.on_drawn import Paired
from ritmelli.features.pairing.state import PairingState
from ritmelli.kernel import Command, Constant, Outcome, Rejected, Role, State, command
from ritmelli.ports.secret.effects import Draw

MISSES = Constant(
    5, "codes", why="Someone on the home network could try codes until one fits."
)
SYSTEMS = (
    ("iPhone", "iPhone"),
    ("iPad", "iPad"),
    ("Android", "Android"),
    ("Windows", "Windows"),
    ("Mac OS", "Mac"),
    ("Linux", "Linux"),
)
BROWSERS = (
    ("SamsungBrowser", "Samsung Internet"),
    ("EdgA", "Edge"),
    ("Edg/", "Edge"),
    ("OPR", "Opera"),
    ("FxiOS", "Firefox"),
    ("Firefox", "Firefox"),
    ("CriOS", "Chrome"),
    ("Chrome", "Chrome"),
    ("Safari", "Safari"),
)


def _named(device: str) -> str:
    found = [
        next((name for mark, name in marks if mark in device), "")
        for marks in (SYSTEMS, BROWSERS)
    ]
    return " · ".join(part for part in found if part)


@command(roles={Role.PC, Role.PHONE, Role.PUBLIC}, example={"code": "123456"})
@dataclass(frozen=True)
class Pair(Command):
    """code is the six digits the pc shows.
    A character other than 0 to 9 does not count, so 482 913 is good.
    device is the User-Agent of the phone's browser, which names the phone on the pc."""

    code: str
    device: str = ""

    def apply(self, state: State, /) -> Outcome[Paired]:
        pairing = state[PairingState]
        if pairing.burned:
            return Outcome(state, rejected=Rejected("pairing.blocked"))
        if pairing.code is None:
            return Outcome(state, rejected=Rejected("pairing.invalid"))
        if hmac.compare_digest(re.sub("[^0-9]", "", self.code), pairing.code):
            paired = replace(pairing, code=None, misses=0)
            draw = Draw("key", _named(self.device))
            return Outcome(state.put(paired), reply_on=draw)
        missed = replace(pairing, misses=pairing.misses + 1)
        if missed.misses < int(MISSES):
            return Outcome(state.put(missed), rejected=Rejected("pairing.invalid"))
        burned = replace(missed, code=None, burned=True)
        return Outcome(state.put(burned), rejected=Rejected("pairing.blocked"))
