"""Request: search the text, pick one hit, and play it now or put it in the queue.
A hit the deck plays, loads or holds paused stays there, and goes on when paused.
Otherwise a paused deck makes the mode now. A hit in the queue is never added twice:
now plays that entry, queue answers with its place. A new hit over a day is refused;
any other plays now when the deck is idle or ended. The reply says what happened, with
the title and the place."""

from dataclasses import dataclass
from typing import Literal

from ritmelli.features.request.on_tracks_found import Requested
from ritmelli.kernel import Command, Constant, Outcome, Rejected, Role, State, command
from ritmelli.sources.effects import SearchTracks

HITS = Constant(
    3, "hits", why="The remote searched for three hits and took the first one."
)


@command(roles={Role.PC, Role.PHONE, Role.REMOTE}, example={"text": "zzz"})
@dataclass(frozen=True)
class Request(Command):
    """text is what to search for, and the spaces at its ends do not count.
    mode now plays the hit in place of the deck.
    another and exact_title are not read yet: the first hit is the pick."""

    TIMEOUT = Constant(30.0, "s", why="A request waits on a search, as a search does.")

    text: str
    mode: Literal["now", "queue"] = "now"
    another: bool = False
    exact_title: bool = False

    def apply(self, state: State, /) -> Outcome[Requested]:
        text = self.text.strip()
        if not text:
            return Outcome(state, rejected=Rejected("request.empty"))
        searched = SearchTracks(text, int(HITS), 0, tag=self.mode)
        return Outcome(state, reply_on=searched)
