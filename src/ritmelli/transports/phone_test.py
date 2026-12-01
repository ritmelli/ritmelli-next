from aiohttp.test_utils import make_mocked_request

from ritmelli.features.pairing.ops.hashed import hashed
from ritmelli.features.pairing.state import PairingState, Phone
from ritmelli.kernel import Role, State
from ritmelli.kernel.command import Registry
from ritmelli.kernel.keeper import Keeper
from ritmelli.transports.http_local import COOKIE, PHONE
from ritmelli.transports.phone import by_address


def test_the_loopback_is_the_pc_and_a_phone_is_known_only_by_its_cookie() -> None:
    paired = Phone("p1", "Android · Chrome", "", "", hashed("good-key"))
    state = State().put(PairingState(phones=(paired,)))
    role_of = by_address(Keeper(Registry({}, (PairingState,), {}), {}, state))
    cookie = {"Cookie": f"{COOKIE}=good-key"}
    asked: list[tuple[str, dict[str, str]]] = [
        ("127.0.0.1", {}),
        ("192.0.2.5", {}),
        ("192.0.2.5", cookie),
    ]
    seen: list[tuple[Role, str | None]] = []
    for remote, headers in asked:
        request = make_mocked_request("GET", "/", headers=headers).clone(remote=remote)
        seen.append((role_of(request), request.get(PHONE)))
    assert seen == [(Role.PC, None), (Role.PUBLIC, None), (Role.PHONE, "p1")]
