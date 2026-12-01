import contextlib
import threading
from collections import OrderedDict
from collections.abc import Callable
from functools import partial
from queue import Empty, SimpleQueue
from time import sleep
from typing import NamedTuple, Protocol

import numpy as np
from numpy.typing import NDArray

from ritmelli.audio.core.deck import Deck
from ritmelli.audio.messages import BLOCK, RATE
from ritmelli.audio.tuning import WAVE_CACHE
from ritmelli.audio.waveform import Accumulator


class Decoder(Protocol):
    def read(self, frames: int) -> NDArray[np.float32] | None: ...

    def close(self) -> None: ...


type OpenDecoder = Callable[[str, float], Decoder]


class Feed(NamedTuple):
    generation: int
    stream: str
    seconds: float
    repeat: bool


class Feeder:
    def __init__(
        self, deck: Deck, open_decoder: OpenDecoder, ahead: int, stream_ahead: int
    ) -> None:
        self._deck = deck
        self._open = open_decoder
        self._ahead = ahead
        self._stream_ahead = stream_ahead
        self._capacity = deck.space()
        self._asked: SimpleQueue[Feed] = SimpleQueue()
        self._wanted: tuple[int, bool] | None = None
        self._decoder: Decoder | None = None
        self._waves: OrderedDict[str, NDArray[np.uint8]] = OrderedDict()

    def ask(self, feed: Feed) -> None:
        self._wanted = (feed.generation, feed.repeat)
        self.close_current()
        self._asked.put(feed)

    def halt(self) -> None:
        self._wanted = None
        self.close_current()

    def set_repeat(self, on: bool) -> None:
        wanted = self._wanted
        if wanted is not None:
            self._wanted = (wanted[0], on)

    def close_current(self) -> None:
        decoder = self._decoder
        if decoder is not None:
            threading.Thread(target=decoder.close).start()

    def waveform(self, stream: str) -> NDArray[np.uint8] | None:
        return self._waves.get(stream)

    def run(self, running: Callable[[], bool]) -> None:
        self._running = running
        while running():
            with contextlib.suppress(Empty):
                self._play(self._asked.get(timeout=BLOCK / RATE))

    def _play(self, feed: Feed) -> None:
        seconds = feed.seconds
        while self._wants(feed) and self._pass(feed, seconds):
            self._deck.again(feed.generation)
            seconds = 0.0

    def _pass(self, feed: Feed, seconds: float) -> bool:
        try:
            decoder = self._open(feed.stream, seconds)
        except Exception as error:
            self._publish(feed, 0, str(error))
            return False
        self._decoder = decoder
        try:
            frames, reason = self._read(feed, decoder, seconds)
            if frames and self._wanted == (feed.generation, True):
                return True
            self._publish(feed, frames, reason)
        finally:
            decoder.close()
        return bool(frames) and self._until(feed, self._deck.clear_end)

    def _read(self, feed: Feed, decoder: Decoder, seconds: float) -> tuple[int, str]:
        http = feed.stream.startswith("http")
        limit = self._stream_ahead if http else self._ahead
        write = partial(self._write, feed.stream)
        accumulator = Accumulator(seconds, write) if http else None
        frames = 0
        try:
            while self._wants(feed) and (block := decoder.read(BLOCK)) is not None:
                if accumulator is not None:
                    accumulator.add(block)
                self._until(feed, partial(self._put, feed.generation, block, limit))
                frames += len(block)
        except Exception as error:
            return frames, str(error)
        finally:
            if accumulator is not None:
                accumulator.flush()
        return frames, "the decoder gave no audio"

    def _write(self, stream: str, first: int, found: NDArray[np.uint8]) -> None:
        kept = self._waves.get(stream, np.zeros((first, 3), np.uint8))
        end = first + len(found)
        wave = np.zeros((max(end, len(kept)), 3), np.uint8)
        wave[: len(kept)] = kept
        wave[first:end] = found
        self._waves[stream] = wave
        self._waves.move_to_end(stream)
        if len(self._waves) > WAVE_CACHE:
            self._waves.popitem(last=False)

    def _put(self, generation: int, block: NDArray[np.float32], limit: int) -> bool:
        kept = self._capacity - self._deck.space()
        return kept < limit and self._deck.put(generation, block)

    def _publish(self, feed: Feed, frames: int, reason: str) -> None:
        if not self._until(feed, lambda: self._deck.generation == feed.generation):
            return
        if frames:
            self._deck.end(feed.generation, frames)
        else:
            self._deck.fail(feed.generation, reason)

    def _wants(self, feed: Feed) -> bool:
        wanted = self._wanted
        return self._running() and wanted is not None and wanted[0] == feed.generation

    def _until(self, feed: Feed, ready: Callable[[], bool]) -> bool:
        while self._wants(feed) and not ready():
            sleep(BLOCK / RATE)
        return self._wants(feed)
