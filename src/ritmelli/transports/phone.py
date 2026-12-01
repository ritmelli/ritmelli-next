from aiohttp import web

from ritmelli.features.pairing.ops.hashed import hashed
from ritmelli.features.pairing.state import PairingState
from ritmelli.kernel import Role
from ritmelli.kernel.keeper import Keeper
from ritmelli.transports.http_local import COOKIE, PHONE, RoleOf


def by_cookie(keeper: Keeper, /) -> RoleOf:
    def role_of(request: web.Request, /) -> Role:
        key_hash = hashed(request.cookies.get(COOKIE, ""))
        for phone in keeper.snapshot().state[PairingState].phones:
            if phone.key_hash == key_hash:
                request[PHONE] = phone.id
                return Role.PHONE
        return Role.PUBLIC

    return role_of


def by_address(keeper: Keeper, /) -> RoleOf:
    phone_or_public = by_cookie(keeper)

    def role_of(request: web.Request, /) -> Role:
        return Role.PC if request.remote == "127.0.0.1" else phone_or_public(request)

    return role_of
