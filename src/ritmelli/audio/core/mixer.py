from collections import deque
from collections.abc import Sequence
from dataclasses import dataclass
from typing import NamedTuple

import numpy as np
from numpy.typing import NDArray

from ritmelli.audio.core.deck import Deck, Measure
from ritmelli.audio.core.meters import Levels
from ritmelli.audio.messages import (
    BLOCK,
    CHANNELS,
    AudioCommand,
    AudioEvent,
    CutVoice,
    Ended,
    Failed,
    Load,
    Measured,
    MonitorMusic,
    MonitorVoice,
    MusicGain,
    Started,
    Unload,
)


class Out(NamedTuple):
    game: NDArray[np.float32]
    headphones: NDArray[np.float32] | None


@dataclass
class Loaded:
    token: int
    started: bool
    over: bool
    measure: Measure | None


class Mixer:
    def __init__(
        self,
        decks: Sequence[Deck],
        levels: Levels,
        inbox: deque[AudioCommand],
        outbox: deque[AudioEvent],
    ) -> None:
        self._decks = decks
        self._levels = levels
        self._inbox = inbox
        self._outbox = outbox
        self._loaded: list[Loaded | None] = [None for _ in decks]
        self._gain = 0.0
        self._music = np.zeros((BLOCK, CHANNELS), np.float32)
        self._game = np.zeros((BLOCK, CHANNELS), np.float32)
        self._headphones = np.zeros((BLOCK, CHANNELS), np.float32)
        self._voice = np.zeros((BLOCK, CHANNELS), np.float32)
        self._silence = np.zeros(BLOCK, np.float32)
        self._heard: NDArray[np.float32] | None = None
        self._music_level = 0.0
        self._voice_level = 0.0
        self.mute = False
        self.frame = 0

    def voice(self, block: NDArray[np.float32] | None) -> None:
        self._heard = block

    def render(self) -> Out:
        while self._inbox:
            self._apply(self._inbox.popleft())
        self._music.fill(0.0)
        for index, loaded in enumerate(self._loaded):
            if loaded is not None and not loaded.over:
                self._measured(self._decks[index], loaded)
                self._play(self._decks[index], loaded)
        np.multiply(self._music, max(self._gain, self._music_level), out=self._game)
        self._levels.hear("track", self._game)
        np.multiply(self._music, self._gain, out=self._game)
        np.clip(self._game, -1.0, 1.0, out=self._game)
        self._levels.hear("out", self._game)
        heard = self._heard
        self._levels.hear("mic", self._silence if heard is None else heard)
        self.frame += BLOCK
        return Out(self._game, self._headphones_of(heard))

    def _headphones_of(
        self, heard: NDArray[np.float32] | None
    ) -> NDArray[np.float32] | None:
        if not (self._music_level or self._voice_level):
            return None
        np.multiply(self._music, self._music_level, out=self._headphones)
        if heard is not None:
            np.multiply(heard[:, None], self._voice_level, out=self._voice)
            np.add(self._headphones, self._voice, out=self._headphones)
        return np.clip(self._headphones, -1.0, 1.0, out=self._headphones)

    def _apply(self, command: AudioCommand) -> None:
        match command:
            case Load():
                self._decks[command.deck].switch(command.generation, command.seconds)
                self._loaded[command.deck] = Loaded(command.token, False, False, None)
            case Unload():
                self._loaded[command.deck] = None
            case MusicGain():
                self._gain = command.level
            case MonitorMusic():
                self._music_level = command.level if command.on else 0.0
            case MonitorVoice():
                self._voice_level = command.level if command.on else 0.0
            case CutVoice():
                self.mute = command.on
            case _:
                pass

    def _measured(self, deck: Deck, loaded: Loaded) -> None:
        measure = deck.measure
        if measure is not None and measure is not loaded.measure:
            loaded.measure = measure
            self._outbox.append(Measured(loaded.token, measure.lufs, measure.whole))

    def _play(self, deck: Deck, loaded: Loaded) -> None:
        seconds = deck.seconds
        block = deck.take()
        if block is not None:
            if not loaded.started:
                loaded.started = True
                self._outbox.append(Started(loaded.token, self.frame, seconds))
            np.add(self._music, block, out=self._music)
        elif deck.ended:
            self._measured(deck, loaded)
            loaded.over = True
            self._outbox.append(Ended(loaded.token, self.frame, deck.seconds))
        elif deck.failed is not None:
            loaded.over = True
            self._outbox.append(Failed(loaded.token, deck.failed))
