"""Save a video to the shelf: it downloads, and the shelf gets its record when the
download ends. A video given by its id or link that is on the shelf already, or one
already downloading, does not download again. As the POST /api/library without play
in `server.py:2055-2073` of `v0.7.0`."""

from dataclasses import dataclass

from ritmelli.kernel import Command, Role, command


@command(roles={Role.PC, Role.PHONE}, example=None)
@dataclass(frozen=True)
class Save(Command):
    """youtube_id, url or query is the video to save: its id, its link, or the text to
    search for it. One of them is needed; with more than one, the first counts.
    title is the label of the download, until the record has its own."""

    youtube_id: str | None = None
    url: str | None = None
    query: str | None = None
    title: str | None = None
