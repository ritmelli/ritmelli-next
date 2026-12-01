"""Enqueue: the entry goes before the similar entries of autoplay; with shuffle on and
no next, at a random place before them. A video on the shelf goes as its record. The
remote queues by request, in mode queue. When the deck is idle or its track ended, the
entry plays now.
In v0.7.0: server.py:452-481, server.py:1267-1350, comandos.py:162-192.
"""

import re
from dataclasses import dataclass

from ritmelli.features.library.state import LibraryState, Record
from ritmelli.features.playback.state import PlaybackState
from ritmelli.features.queue.ops.advance import advance
from ritmelli.features.queue.ops.numbered import numbered
from ritmelli.features.queue.ops.place import place
from ritmelli.features.queue.ops.shelved import shelved
from ritmelli.features.queue.state import Entry
from ritmelli.kernel import (
    Command,
    Constant,
    Outcome,
    Rejected,
    Result,
    Role,
    State,
    command,
)

DAY = Constant(
    86400.0, "s", why="The longest video v0.7.0 queues: its waveform is sized by it."
)
VIDEO = re.compile(r"[A-Za-z0-9_-]{11}")
LINK = re.compile(r"(?:v=|youtu\.be/|shorts/|embed/)([A-Za-z0-9_-]{11})")


@dataclass(frozen=True)
class Queued(Result):
    qid: str
    position: int
    playing: bool


def _entry_of(record: Record, /) -> Entry:
    return Entry(
        "",
        f"shelf:{record.id}",
        record.title,
        record.duration,
        record.channel,
        record.thumb,
        album_title=record.album_title,
        album_artist=record.album_artist,
    )


@command(roles={Role.PC, Role.PHONE}, example={"id": "r1"})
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

    def apply(self, state: State, /) -> Outcome[Queued]:
        found = self._entry(state)
        if isinstance(found, Rejected):
            return Outcome(state, rejected=found)
        state, entry = numbered(state, found)
        state, at = place(state, entry, self.next)
        idle = state[PlaybackState].status in ("idle", "ended")
        played = advance(state, qid=entry.qid) if idle else None
        if played is None:
            return Outcome(state, result=Queued(entry.qid, at + 1, playing=False))
        state, resolve = played
        queued = Queued(entry.qid, at + 1, playing=True)
        return Outcome(state, effects=(resolve,), result=queued)

    def _entry(self, state: State, /) -> Entry | Rejected:
        if self.id is not None:
            shelf = [each for each in state[LibraryState].shelf if each.id == self.id]
            return _entry_of(shelf[0]) if shelf else Rejected("queue.not_on_shelf")
        target = self.youtube_id or self.url
        if target is None:
            return Rejected("queue.nothing_to_queue")
        if self.duration is not None and self.duration < 0:
            return Rejected("queue.bad_duration")
        if self.duration is not None and self.duration > DAY:
            return Rejected("queue.too_long")
        return self._video(state, target)

    def _video(self, state: State, target: str, /) -> Entry | Rejected:
        link = LINK.search(target)
        video = link[1] if link else target if VIDEO.fullmatch(target) else None
        record = shelved(state, video) if video else None
        if record:
            return _entry_of(record)
        if not (video or target.startswith(("http://", "https://"))):
            return Rejected("queue.bad_video")
        ref = f"youtube:{video or target}"
        title = self.title or target
        return Entry("", ref, title, self.duration, self.channel, self.thumb)
