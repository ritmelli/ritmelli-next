from dataclasses import dataclass

from ritmelli.kernel import slice_


@dataclass(frozen=True)
class Phone:
    id: str
    name: str
    since: str
    seen: str
    key_hash: str


@slice_
@dataclass(frozen=True)
class PairingState:
    phones: tuple[Phone, ...] = ()
    code: str | None = None
    burned: bool = False
    home_url: str | None = None
    misses: int = 0
