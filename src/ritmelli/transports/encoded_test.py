from dataclasses import replace

import pytest

from ritmelli.features.library.state import LibraryState, Record
from ritmelli.features.mix.state import MixState
from ritmelli.features.pairing.state import PairingState
from ritmelli.kernel import Role, State
from ritmelli.kernel.codec import encode
from ritmelli.kernel.keeper import Snapshot
from ritmelli.kernel.state import visible
from ritmelli.transports import http_local
from ritmelli.transports.http_local import Encoded

SHELF = tuple(
    Record(f"r{n}", f"Record {n}", 180.0, None, None, None, "2000-01-01T00:00:00")
    for n in range(2000)
)


def whole(now: Snapshot, role: Role, /) -> bytes:
    seen = {"rev": now.rev, "state": visible(now.state, role)}
    return f"event: state\ndata: {encode(seen)}\n\n".encode()


def test_a_new_volume_over_a_shelf_of_2000_records_encodes_again_only_the_mix(
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    shelf = State().put(LibraryState(shelf=SHELF))
    before = Snapshot(1, shelf.put(MixState(volume=0.5)))
    after = Snapshot(2, before.state.put(MixState(volume=0.3)))
    encoded, again = Encoded(), list[list[str]]()
    encoded.state(before, Role.PC)

    def counted(value: dict[str, object], /) -> str:
        again.append([*value])
        return encode(value)

    def looked(state: State, role: Role, /) -> dict[str, dict[str, object]]:
        seen = visible(state, role)
        again.append([*seen])
        return seen

    monkeypatch.setattr(http_local, "encode", counted)
    monkeypatch.setattr(http_local, "visible", looked)
    assert encoded.state(after, Role.PC) == whole(after, Role.PC)
    assert again == [["mix"], ["volume"]]


def test_the_pc_and_the_phone_each_get_the_bytes_of_what_they_see() -> None:
    library = LibraryState(shelf=SHELF[:2])
    first = State().put(library).put(PairingState())
    snapshots = (
        Snapshot(1, first),
        Snapshot(2, first.put(LibraryState(shelf=SHELF[:3]))),
    )
    roles = (Role.PC, Role.PHONE)
    encoded = Encoded()
    made = [encoded.state(now, role) for now in snapshots for role in roles]
    assert made == [whole(now, role) for now in snapshots for role in roles]


def test_the_connections_of_one_role_share_the_bytes_made_once_for_each_rev() -> None:
    now = Snapshot(1, State().put(MixState()))
    encoded = Encoded()
    made = encoded.state(now, Role.PC)
    encoded.state(now, Role.PHONE)
    assert encoded.state(now, Role.PC) is made


def test_a_record_heard_on_the_deck_encodes_again_the_listen_fields_not_the_shelf(
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    library = LibraryState(
        SHELF, listen_ref="shelf:r1", listen_from=9.0, listen_left=21.0
    )
    before = Snapshot(1, State().put(library))
    heard = replace(library, listen_ref="shelf:r2", listen_from=0.0, listen_left=30.0)
    after = Snapshot(2, State().put(heard))
    roles = (Role.PC, Role.PHONE)
    encoded, again = Encoded(), list[list[str]]()
    for role in roles:
        encoded.state(before, role)

    def counted(value: dict[str, object], /) -> str:
        again.append([*value])
        return encode(value)

    monkeypatch.setattr(http_local, "encode", counted)
    made = [encoded.state(after, role) for role in roles]
    assert made == [whole(after, role) for role in roles]
    assert again == [["listen_ref"], ["listen_from"], ["listen_left"]]
