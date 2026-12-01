from dataclasses import dataclass

import segno

from ritmelli.features.pairing.state import PairingState
from ritmelli.kernel import Result


@dataclass(frozen=True)
class Pairing(Result):
    url: str | None
    code: str | None
    burned: bool
    qr: tuple[str, ...]


def _rows(text: str, /) -> tuple[str, ...]:
    code = segno.make(text, error="m", micro=False)
    rows = code.matrix_iter(border=0)
    return tuple("".join("1" if dark else "0" for dark in row) for row in rows)


def shown(pairing: PairingState, /) -> Pairing:
    url, code = pairing.home_url, pairing.code
    if url is None:
        return Pairing(None, None, False, ())
    qr = () if code is None else _rows(f"{url}?pair={code}")
    return Pairing(url, code, pairing.burned, qr)
