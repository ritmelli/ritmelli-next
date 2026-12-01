import threading

import numpy as np
import pytest
from numpy.typing import NDArray

from ritmelli.audio import run
from ritmelli.audio.effects import FileReleased, LoadDeck, StopDeck
from ritmelli.audio.feeder import Claims
from ritmelli.audio.feeder_test import Frozen, Tape, music, opener
from ritmelli.audio.messages import BLOCK, Released
from ritmelli.audio.sound import Sound
from ritmelli.audio.sound_test import Realtime
from ritmelli.kernel import Event


class Closing:
    def __init__(self, claims: Claims) -> None:
        self._claims = claims
        self.seen: list[list[Released]] = []

    def read(self, frames: int) -> NDArray[np.float32] | None:
        return music(1.0)[:frames]

    def close(self) -> None:
        self.seen.append(self._claims.released())


def test_a_decoder_closed_twice_gives_one_released_after_its_close_returned() -> None:
    claims = Claims()
    inner = Closing(claims)
    decoder = claims.track("a.webm", inner)
    block = decoder.read(BLOCK)
    decoder.close()
    decoder.close()
    assert block is not None and float(block[0, 0]) == 1.0
    assert (inner.seen, claims.released()) == ([[]], [Released(stream="a.webm")])


def test_two_decoders_of_one_stream_give_one_released_when_the_second_closes() -> None:
    claims = Claims()
    first = claims.track("a.webm", Tape(music(), None))
    second = claims.track("a.webm", Tape(music(), None))
    first.close()
    open_one = claims.released()
    second.close()
    assert (open_one, claims.released()) == ([], [Released(stream="a.webm")])


def test_a_hold_puts_the_released_off_until_its_drop() -> None:
    claims = Claims()
    decoder = claims.track("a.webm", Tape(music(), None))
    claims.hold("a.webm")
    decoder.close()
    held = claims.released()
    claims.drop("a.webm")
    assert (held, claims.released()) == ([], [Released(stream="a.webm")])


def test_the_streams_do_not_mix() -> None:
    claims = Claims()
    file = claims.track("a.webm", Tape(music(), None))
    stream = claims.track("https://b", Tape(music(), None))
    stream.close()
    first = claims.released()
    file.close()
    assert (first, claims.released()) == (
        [Released(stream="https://b")],
        [Released(stream="a.webm")],
    )


def test_the_pump_posts_file_released_once_the_deck_closed_its_decoder(
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    monkeypatch.setattr(run, "_attached", None)
    frozen, posted, arrived = Frozen(), list[tuple[Event, bool]](), threading.Event()

    def post(event: Event) -> None:
        posted.append((event, frozen.closed.is_set()))
        arrived.set()

    sound = Sound(lambda: None, opener(frozen), Realtime(), run.on_event, None)
    run.attach(sound, post)
    sound.start()
    run.load_deck(LoadDeck("a.webm", 0.0, False, None), post)
    assert frozen.reading.wait(1)
    run.stop_deck(StopDeck(), post)
    assert arrived.wait(1)
    sound.stop()
    assert posted == [(FileReleased(stream="a.webm"), True)]
