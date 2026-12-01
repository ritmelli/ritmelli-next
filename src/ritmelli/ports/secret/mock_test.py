from ritmelli.kernel import Event
from ritmelli.ports.secret.effects import Draw, Drawn
from ritmelli.ports.secret.mock import draw


def test_the_mock_draws_the_code_123456_and_counts_the_keys_from_1() -> None:
    code, first, second = Draw("code", ""), Draw("key", "a"), Draw("key", "b")
    events: list[Event] = []
    for sent in (code, first, second):
        draw(sent, events.append)
    at = "2026-01-01T00:00:00+00:00"
    assert events == [
        Drawn(code, "123456", at),
        Drawn(first, "mock-key-1", at),
        Drawn(second, "mock-key-2", at),
    ]


def test_the_next_test_counts_the_keys_from_1_again() -> None:
    key = Draw("key", "c")
    events: list[Event] = []
    draw(key, events.append)
    assert events == [Drawn(key, "mock-key-1", "2026-01-01T00:00:00+00:00")]
