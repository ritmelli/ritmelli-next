import contextlib
import threading
from collections import OrderedDict, deque
from collections.abc import Callable
from functools import partial
from queue import Empty, SimpleQueue
from time import sleep
from typing import NamedTuple, Protocol

import numpy as np
from numpy.typing import NDArray

from ritmelli.audio.core.deck import Deck
from ritmelli.audio.core.mixer import Decoded
from ritmelli.audio.loudness.meter import Loudness, gain_db
from ritmelli.audio.messages import BLOCK, CHANNELS, RATE, Released
from ritmelli.audio.tuning import LOUDNESS_GUESS_S, LOUDNESS_LATE_GUESS_S, WAVE_CACHE
from ritmelli.audio.waveform import Accumulator


class Decoder(Protocol):
    def read(self, frames: int) -> NDArray[np.float32] | None: ...

    def close(self) -> None: ...


type OpenDecoder = Callable[[str, float], Decoder]


class Claimed:
    def __init__(self, decoder: Decoder, drop: Callable[[], None]) -> None:
        self._decoder = decoder
        self._drop = drop
        self._first = threading.Lock()

    def read(self, frames: int) -> NDArray[np.float32] | None:
        return self._decoder.read(frames)

    def close(self) -> None:
        if self._first.acquire(blocking=False):
            self._decoder.close()
            self._drop()


class Claims:
    def __init__(self) -> None:
        self._changes = deque[tuple[str, int]]()
        self._held: dict[str, int] = {}

    def track(self, stream: str, decoder: Decoder) -> Decoder:
        self.hold(stream)
        return Claimed(decoder, partial(self.drop, stream))

    def hold(self, stream: str) -> None:
        self._changes.append((stream, 1))

    def drop(self, stream: str) -> None:
        self._changes.append((stream, -1))

    def released(self) -> list[Released]:
        gone: list[Released] = []
        while self._changes:
            stream, step = self._changes.popleft()
            left = self._held.pop(stream, 0) + step
            if left:
                self._held[stream] = left
            else:
                gone.append(Released(stream))
        return gone


class Feed(NamedTuple):
    generation: int
    stream: str
    seconds: float
    measure: bool
    repeat: bool


class Measuring:
    def __init__(self, deck: Deck, feed: Feed) -> None:
        self._deck = deck
        self._feed = feed
        self._loudness = Loudness()
        self._guesses = [LOUDNESS_GUESS_S, LOUDNESS_LATE_GUESS_S]

    def hear(self, block: NDArray[np.float32]) -> None:
        if not self._feed.measure:
            return
        self._loudness.hear(block)
        if self._guesses and self._loudness.seconds >= self._guesses[0]:
            del self._guesses[0]
            self._mark(False)

    def stop(self, whole: bool) -> None:
        if whole or self._guesses:
            self._mark(whole)

    def _mark(self, whole: bool) -> None:
        lufs = self._loudness.lufs()
        if lufs is not None:
            self._deck.measured(self._feed.generation, lufs, gain_db(lufs), whole)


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
        self._running: Callable[[], bool] = lambda: False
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
        while self._wants(feed) and self._pass(feed):
            self._deck.again(feed.generation)
            feed = feed._replace(seconds=0.0, measure=False)

    def _pass(self, feed: Feed) -> bool:
        try:
            decoder = self._open(feed.stream, feed.seconds)
        except Exception as error:
            self._publish(feed, 0, str(error))
            return False
        self._decoder = decoder
        try:
            frames, reason = self._read(feed, decoder)
            if frames and self._wanted == (feed.generation, True):
                return True
            self._publish(feed, frames, reason)
        finally:
            self._decoder = None
            decoder.close()
        return bool(frames) and self._until(feed, self._deck.clear_end)

    def _read(self, feed: Feed, decoder: Decoder) -> tuple[int, str]:
        http = feed.stream.startswith("http")
        limit = self._stream_ahead if http else self._ahead
        write = partial(self._write, feed.stream)
        accumulator = Accumulator(feed.seconds, write) if http else None
        measuring = Measuring(self._deck, feed)
        frames = 0
        reason = "the decoder gave no audio"
        whole = feed.seconds == 0
        try:
            while self._wants(feed) and (block := decoder.read(BLOCK)) is not None:
                if accumulator is not None:
                    accumulator.add(block)
                self._until(feed, partial(self._put, feed.generation, block, limit))
                frames += len(block)
                measuring.hear(block)
        except Exception as error:
            reason = str(error)
            whole = False
        finally:
            if accumulator is not None:
                accumulator.flush()
        if self._wants(feed):
            measuring.stop(whole)
        return frames, reason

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


class QuickSoundBank:
    def __init__(
        self, open_decoder: OpenDecoder, claims: Claims, cache: int, cache_mb: int
    ) -> None:
        self._open = open_decoder
        self._claims = claims
        self._cache_sounds = cache
        self._cache_bytes = cache_mb * 2**20
        self.slots: dict[int, Decoded] = {}
        self._streams: dict[int, str] = {}
        self._decoded = deque[tuple[str, float, NDArray[np.float32]]]()
        self._cache = OrderedDict[tuple[str, float], NDArray[np.float32]]()

    def load(self, slot: int, stream: str, seconds: float) -> None:
        self._claims.hold(stream)
        self._streams[slot] = stream
        audio = self._cached(stream, seconds)
        decoded = self.slots[slot] = Decoded(audio)
        if audio is None:
            threading.Thread(
                target=self._decode, args=(slot, decoded, stream, seconds), daemon=True
            ).start()

    def release(self, slot: int) -> None:
        del self.slots[slot]
        self._claims.drop(self._streams.pop(slot))

    def keep(self, stream: str, seconds: float, audio: NDArray[np.float32]) -> None:
        self._decoded.append((stream, seconds, audio))

    def _cached(self, stream: str, seconds: float) -> NDArray[np.float32] | None:
        cache = self._cache
        while self._decoded:
            kept_stream, kept_seconds, kept = self._decoded.popleft()
            cache[kept_stream, kept_seconds] = kept
        while (
            len(cache) > self._cache_sounds
            or sum(kept.nbytes for kept in cache.values()) > self._cache_bytes
        ):
            cache.popitem(last=False)
        audio = cache.get((stream, seconds))
        if audio is not None:
            cache.move_to_end((stream, seconds))
        return audio

    def _decode(self, slot: int, decoded: Decoded, stream: str, seconds: float) -> None:
        frames = int(seconds * RATE)
        blocks = [np.zeros((0, CHANNELS), np.float32)]
        got = 0
        with contextlib.suppress(Exception):
            decoder = self._open(stream, 0.0)
            try:
                while (
                    self.slots.get(slot) is decoded
                    and got < frames
                    and (block := decoder.read(min(BLOCK, frames - got))) is not None
                ):
                    blocks.append(block)
                    got += len(block)
            finally:
                decoder.close()
        audio = np.concatenate(blocks)
        if got and self.slots.get(slot) is decoded:
            self.keep(stream, seconds, audio)
        decoded.audio = audio
