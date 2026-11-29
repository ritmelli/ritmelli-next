"""Enqueue: the entry goes before the similar entries of autoplay, or right after the deck
with next; with shuffle on, at a random place before them. A track off the shelf starts
to download. The remote queues only a record of the shelf or a YouTube video, with the
thumb of that video. When the deck is idle or its track ended, the entry plays now.
In v0.7.0: server.py:1267-1350, comandos.py:169-192.
"""

from dataclasses import dataclass

from ritmelli.kernel import Command, Role, command


@command(roles={Role.PC, Role.PHONE, Role.REMOTE}, example=None)
@dataclass(frozen=True)
class Enqueue(Command):
    """id is a record of the shelf. youtube_id is a YouTube video, and url a link, in
    place of an id. title, channel, thumb and duration, in seconds up to a day, tell of a
    video off the shelf. next puts the entry right after the deck."""

    id: str | None = None
    youtube_id: str | None = None
    url: str | None = None
    title: str | None = None
    channel: str | None = None
    thumb: str | None = None
    duration: float | None = None
    next: bool = False
