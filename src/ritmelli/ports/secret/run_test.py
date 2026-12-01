import re
import secrets
from datetime import UTC, datetime
from typing import Literal

import pytest

from ritmelli.kernel import Event
from ritmelli.ports.secret import run
from ritmelli.ports.secret.effects import Draw, Drawn


def drawn(kind: Literal["code", "key"]) -> Drawn:
    sent = Draw(kind, "Android · Chrome")
    events: list[Event] = []
    run.draw(sent, events.append)
    [event] = events
    assert isinstance(event, Drawn) and event.of is sent
    return event


def test_a_code_is_drawn_below_a_million_and_keeps_its_zeros(
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    asked: list[int] = []

    def randbelow(n: int) -> int:
        asked.append(n)
        return 42

    monkeypatch.setattr(secrets, "randbelow", randbelow)
    assert (drawn("code").value, asked) == ("000042", [1_000_000])


def test_a_key_is_43_characters_of_the_url_alphabet_and_never_the_same() -> None:
    first, second = drawn("key").value, drawn("key").value
    assert re.fullmatch(r"[A-Za-z0-9_-]{43}", first)
    assert first != second


def test_a_draw_says_the_time_in_utc_to_the_second() -> None:
    before = datetime.now(UTC).replace(microsecond=0)
    at = drawn("code").at
    after = datetime.now(UTC)
    assert re.fullmatch(r"[0-9-]{10}T[0-9:]{8}\+00:00", at)
    assert before <= datetime.fromisoformat(at) <= after
