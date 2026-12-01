from collections import deque
from collections.abc import Sequence
from dataclasses import dataclass
from typing import NamedTuple

import numpy as np
from numpy.typing import NDArray

from ritmelli.audio.core.deck import Deck
from ritmelli.audio.core.meters import Levels
from ritmelli.audio.messages import (
    BLOCK,
    CHANNELS,
    AudioCommand,
    AudioEvent,
    Ended,
    Failed,
    Load,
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
        self.frame = 0

    def render(self) -> Out:
        while self._inbox:
            self._apply(self._inbox.popleft())
        self._music.fill(0.0)
        for index, loaded in enumerate(self._loaded):
            if loaded is not None and not loaded.over:
                self._play(self._decks[index], loaded)
        np.multiply(self._music, self._gain, out=self._music)
        self._levels.hear("track", self._music)
        np.clip(self._music, -1.0, 1.0, out=self._game)
        self._levels.hear("out", self._game)
        self.frame += BLOCK
        return Out(self._game, None)

    def _apply(self, command: AudioCommand) -> None:
        match command:
            case Load():
                self._decks[command.deck].switch(command.generation, command.seconds)
                self._loaded[command.deck] = Loaded(command.token, False, False)
            case Unload():
                self._loaded[command.deck] = None
            case MusicGain():
                self._gain = command.level
            case _:
                pass

    def _play(self, deck: Deck, loaded: Loaded) -> None:
        seconds = deck.seconds
        block = deck.take()
        if block is not None:
            if not loaded.started:
                loaded.started = True
                self._outbox.append(Started(loaded.token, self.frame, seconds))
            np.add(self._music, block, out=self._music)
        elif deck.ended:
            loaded.over = True
            self._outbox.append(Ended(loaded.token, self.frame, deck.seconds))
        elif deck.failed is not None:
            loaded.over = True
            self._outbox.append(Failed(loaded.token, deck.failed))
