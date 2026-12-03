"""Autoplay: while it is on, the queue never runs out. Each YouTube video that starts on
the deck, a record of the shelf by its video, asks for similar tracks, and up to 5 sit
at the end of the queue: none a person took out, none that played, none already in it.
On asks for the video on the deck; off takes the similar entries out of the queue. It is
saved, and a new install starts with it on.
See `automatico.py:76-83` of `v0.7.0`, `automatico.py:114-129` of `v0.7.0`,
`automatico.py:229-238` of `v0.7.0`, `server.py:588-589` of `v0.7.0` and
`server.py:2240-2242` of `v0.7.0`.
"""

from dataclasses import dataclass, replace

from ritmelli.features.autoplay.ops.ask_similar import ask_similar
from ritmelli.features.autoplay.state import AutoplayState
from ritmelli.features.queue.ops.drop_similar import drop_similar
from ritmelli.kernel import Command, Outcome, Result, Role, State, command
from ritmelli.storage.effects import SaveSettings


@command(roles={Role.PC, Role.PHONE}, example={"on": True})
@dataclass(frozen=True)
class Autoplay(Command):
    """on turns autoplay on when true and off when false."""

    on: bool

    def apply(self, state: State, /) -> Outcome[Result]:
        switched = state.put(replace(state[AutoplayState], on=self.on))
        left = switched if self.on else drop_similar(switched)
        saved = SaveSettings("autoplay.on", self.on)
        return Outcome(left, effects=(saved, *ask_similar(left)))
