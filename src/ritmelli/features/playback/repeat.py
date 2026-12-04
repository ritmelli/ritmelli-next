"""Repeat: the record on the deck plays again each time it ends. Turned on at its end,
it plays again now. It is not saved. As `server.py:2236-2237` of `v0.7.0`."""

from dataclasses import dataclass, replace

from ritmelli.audio.effects import RepeatDeck, SeekDeck
from ritmelli.features.playback.state import PlaybackState
from ritmelli.features.transition.state import DeckChanged
from ritmelli.kernel import Command, Outcome, Result, Role, State, command


@command(roles={Role.PC, Role.PHONE}, example={"on": True})
@dataclass(frozen=True)
class Repeat(Command):
    """on turns repeat on or off."""

    on: bool

    def apply(self, state: State, /) -> Outcome[Result]:
        before = state[PlaybackState]
        deck = replace(before, repeat=self.on)
        if not self.on or deck.status != "ended":
            changed = (DeckChanged(moved=False),) if before.repeat != self.on else ()
            effects = (RepeatDeck(self.on),)
            return Outcome(state.put(deck), effects=effects, events=changed)
        again = state.put(replace(deck, status="playing"))
        return Outcome(again, effects=(RepeatDeck(True), SeekDeck(0.0)))
