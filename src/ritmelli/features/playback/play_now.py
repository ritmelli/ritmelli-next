"""Play a video now, from the start and never on top: one on the shelf from its file, and
another from its stream while it downloads. The track that leaves the deck goes to the
history. As `server.py:2055-2076` of `v0.7.0`."""

from dataclasses import dataclass

from ritmelli.kernel import Command, Role, command


@command(roles={Role.PC, Role.PHONE}, example=None)
@dataclass(frozen=True)
class PlayNow(Command):
    """youtube_id, url or query names the video, the first one given: its id, its link,
    or a text to search.
    title, channel, thumb and duration, in seconds up to a day, are what the deck shows
    of a video the shelf lacks."""

    youtube_id: str | None = None
    url: str | None = None
    query: str | None = None
    title: str | None = None
    channel: str | None = None
    thumb: str | None = None
    duration: float | None = None
