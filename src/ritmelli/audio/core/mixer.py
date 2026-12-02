from collections import deque
from collections.abc import Sequence
from dataclasses import dataclass
from typing import NamedTuple

import numpy as np
from numpy.typing import NDArray

from ritmelli.audio.core.deck import Deck, Measure
from ritmelli.audio.core.limiter import Limiter
from ritmelli.audio.core.meters import Levels
from ritmelli.audio.messages import (
    BLOCK,
    CHANNELS,
    RATE,
    AudioCommand,
    AudioEvent,
    AutoGain,
    Continue,
    Continued,
    CutVoice,
    DeckGain,
    Ended,
    Failed,
    Held,
    Hold,
    Jump,
    Load,
    Loop,
    Measured,
    MonitorMusic,
    MonitorVoice,
    Moved,
    MusicGain,
    Preset,
    Started,
    Starved,
    Unload,
)


class Out(NamedTuple):
    game: NDArray[np.float32]
    headphones: NDArray[np.float32] | None


@dataclass
class Loaded:
    token: int
    started: bool = False
    over: bool = False
    paused: bool = False
    fed: bool = False
    jump: Jump | None = None
    measure: Measure | None = None
    gain: float | None = None
    goal_db: float = 0.0


class Mixer:
    def __init__(
        self,
        decks: Sequence[Deck],
        levels: Levels,
        inbox: deque[AudioCommand],
        outbox: deque[AudioEvent],
        ramp_db_s: float,
        limit_ahead: int,
        limit_release_s: float,
    ) -> None:
        self._decks = decks
        self._levels = levels
        self._inbox = inbox
        self._outbox = outbox
        self._loaded: list[Loaded | None] = [None for _ in decks]
        self._loop = False
        self._gain = 0.0
        self._music = np.zeros((BLOCK, CHANNELS), np.float32)
        self._raw = np.zeros((BLOCK, CHANNELS), np.float32)
        self._lifted = np.zeros((BLOCK, CHANNELS), np.float32)
        self._auto_gain = True
        self._step = 10 ** (ramp_db_s * BLOCK / RATE / 20)
        self._steps = np.linspace(0.0, 1.0, BLOCK)[:, None]
        self._ramp = np.ones_like(self._steps)
        self._limiter = Limiter(limit_ahead, limit_release_s)
        self._game = np.zeros((BLOCK, CHANNELS), np.float32)
        self._headphones = np.zeros((BLOCK, CHANNELS), np.float32)
        self._voice = np.zeros((BLOCK, CHANNELS), np.float32)
        self._silence = np.zeros(BLOCK, np.float32)
        self._heard: NDArray[np.float32] | None = None
        self._music_level = 0.0
        self._voice_level = 0.0
        self.mute = False
        self.preset: Preset | None = None
        self.frame = 0

    def voice(self, block: NDArray[np.float32] | None) -> None:
        self._heard = block

    def render(self) -> Out:
        while self._inbox:
            self._apply(self._inbox.popleft())
        self._music.fill(0.0)
        self._raw.fill(0.0)
        for index, loaded in enumerate(self._loaded):
            if loaded is not None and not loaded.over:
                self._measured(self._decks[index], loaded)
                if not loaded.paused:
                    self._play(self._decks[index], loaded)
        self._limiter.limit(self._music, self._raw)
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
                self._limiter.clear()
                self._settle(self._loaded[command.deck])
                self._decks[command.deck].switch(command.generation, command.seconds)
                self._loaded[command.deck] = Loaded(command.token)
                self._loop = False
            case Unload():
                self._limiter.clear()
                self._settle(self._loaded[command.deck])
                self._loaded[command.deck] = None
            case Hold():
                seconds = self._pause(command.deck, True)
                self._outbox.append(Held(command.token, self.frame, seconds))
            case Continue():
                seconds = self._pause(command.deck, False)
                self._outbox.append(Continued(command.token, self.frame, seconds))
            case Jump():
                self._jump(command)
            case Loop():
                self._loop = command.on
            case _:
                self._apply_mix(command)

    def _apply_mix(self, command: AudioCommand) -> None:
        match command:
            case MusicGain():
                self._gain = command.level
            case MonitorMusic():
                self._music_level = command.level if command.on else 0.0
            case MonitorVoice():
                self._voice_level = command.level if command.on else 0.0
            case CutVoice():
                self.mute = command.on
            case Preset():
                self.preset = command
            case AutoGain():
                self._auto_gain = command.on
            case DeckGain():
                self._aim(command)
            case _:
                pass

    def _aim(self, command: DeckGain) -> None:
        loaded = self._loaded[command.deck]
        if loaded is not None:
            loaded.goal_db = command.db

    def _pause(self, index: int, paused: bool) -> float:
        loaded = self._loaded[index]
        if loaded is None:
            return 0.0
        loaded.paused = paused and not loaded.over
        return self._decks[index].seconds

    def _jump(self, jump: Jump) -> None:
        loaded = self._loaded[jump.deck]
        if loaded is None:
            self._outbox.append(Moved(jump.token, self.frame, 0.0))
            return
        self._settle(loaded)
        self._limiter.clear()
        self._decks[jump.deck].switch(jump.generation, jump.seconds)
        loaded.over = False
        loaded.fed = False
        loaded.jump = jump
        if loaded.paused:
            self._settle(loaded)

    def _settle(self, loaded: Loaded | None) -> None:
        if loaded is not None and loaded.jump is not None:
            jump = loaded.jump
            loaded.jump = None
            self._outbox.append(Moved(jump.token, self.frame, jump.seconds))

    def _measured(self, deck: Deck, loaded: Loaded) -> None:
        measure = deck.measure
        if measure is not None and measure is not loaded.measure:
            loaded.measure = measure
            loaded.goal_db = measure.gain_db
            self._outbox.append(Measured(loaded.token, measure.lufs, measure.whole))

    def _play(self, deck: Deck, loaded: Loaded) -> None:
        if self._loop:
            deck.rewind()
        seconds = deck.seconds
        block = deck.take()
        failed = deck.failed
        if block is not None:
            if not loaded.started:
                loaded.started = True
                self._outbox.append(Started(loaded.token, self.frame, seconds))
            self._settle(loaded)
            loaded.fed = True
            self._lift(loaded, block)
        elif failed is not None and not loaded.started:
            loaded.over = True
            self._outbox.append(Failed(loaded.token, failed))
        elif failed is not None or (deck.ended and not self._loop):
            self._measured(deck, loaded)
            self._settle(loaded)
            loaded.over = True
            self._outbox.append(Ended(loaded.token, self.frame, deck.seconds))
        elif deck.ended:
            loaded.fed = False
        elif loaded.fed:
            loaded.fed = False
            self._outbox.append(Starved(loaded.token, self.frame))

    def _lift(self, loaded: Loaded, block: NDArray[np.float32]) -> None:
        goal = 10 ** ((loaded.goal_db if self._auto_gain else 0.0) / 20)
        gain = goal if loaded.gain is None else loaded.gain
        loaded.gain = min(max(goal, gain / self._step), gain * self._step)
        np.power(loaded.gain / gain, self._steps, out=self._ramp)
        np.multiply(self._ramp, gain, out=self._ramp)
        np.multiply(block, self._ramp, out=self._lifted)
        np.add(self._music, self._lifted, out=self._music)
        np.add(self._raw, block, out=self._raw)
