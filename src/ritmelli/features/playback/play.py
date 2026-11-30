"""Play a record of the shelf, on the deck or on top of the music. The track that leaves
the deck goes to the history. A record the shelf lacks is refused. As
`server.py:2159-2166` of v0.7.0."""

from dataclasses import dataclass

from ritmelli.kernel import Command, Role, command


@command(roles={Role.PC, Role.PHONE, Role.REMOTE}, example=None)
@dataclass(frozen=True)
class Play(Command):
    """id is the record of the shelf.
    start is the second it plays from, up to its length.
    resume plays it from where it stopped last, when start is none; with neither, it
    plays from 0.
    repeat turns repeat on or off; none keeps it for the same record and turns it off
    for another.
    on_top is true to play it on top of the music and false for the deck; none plays a
    record of up to 15 s on top when start is none and resume is off."""

    id: str
    start: float | None = None
    resume: bool = False
    repeat: bool | None = None
    on_top: bool | None = None
