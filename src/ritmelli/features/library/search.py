"""Search the sources for tracks. The reply waits for the hits, or for why none came.
Two searches never cancel each other: the phone and the pc each get their own reply."""

from dataclasses import dataclass

from ritmelli.features.library.on_tracks_found import Found
from ritmelli.kernel import Command, Constant, Outcome, Rejected, Role, State, command
from ritmelli.sources.effects import SearchTracks

MOST = Constant(20, "hits", why="The screen asks for a page of 20 hits.")
LAST = Constant(200, "hits", why="Loading more reads every earlier hit again.")


@command(roles={Role.PC, Role.PHONE}, example={"text": "one"})
@dataclass(frozen=True)
class Search(Command):
    """text is what to look for, and the spaces at its ends do not count.
    count is how many hits, from 1 to 20.
    start is the first hit, from 0 up to 200 minus count."""

    TIMEOUT = Constant(
        30.0, "s", why="A caller on the PC gives up on a search after 30 s today."
    )

    text: str
    count: int = 8
    start: int = 0

    def apply(self, state: State, /) -> Outcome[Found]:
        text = self.text.strip()
        if not text:
            return Outcome(state, rejected=Rejected("search.empty"))
        count = max(1, min(int(MOST), self.count))
        start = max(0, min(int(LAST) - count, self.start))
        return Outcome(state, reply_on=SearchTracks(text, count, start))
