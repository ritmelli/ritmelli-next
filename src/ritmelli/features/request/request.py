"""Request: search the text, pick one hit, and play it now or put it in the queue.
A hit the deck plays, loads or holds paused stays there, and goes on when paused.
Otherwise a paused deck makes the mode now. A hit in the queue is never added twice:
now plays that entry, queue answers with its place. A new hit plays now when the deck
is idle or ended. The reply says what happened, with the title and the place."""

from dataclasses import dataclass
from typing import Literal

from ritmelli.kernel import Command, Role, command


@command(roles={Role.PC, Role.PHONE, Role.REMOTE}, example=None)
@dataclass(frozen=True)
class Request(Command):
    """mode now plays the hit in place of the deck. another skips the track on the deck,
    the queue, the tracks played and other versions of the one on the deck. exact_title
    prefers a hit that is not a version the text did not ask for, such as live or a
    remix, unless another is on."""

    text: str
    mode: Literal["now", "queue"] = "now"
    another: bool = False
    exact_title: bool = False
