from dataclasses import dataclass

from ritmelli.features.playback.ops.resumed import resumed
from ritmelli.features.playback.state import PlaybackState, Track
from ritmelli.features.queue.ops.numbered import numbered
from ritmelli.features.queue.ops.place import place
from ritmelli.features.queue.ops.shelved import shelved
from ritmelli.features.queue.ops.take import take
from ritmelli.features.queue.ops.too_long import too_long
from ritmelli.features.queue.ops.video_of import video_of
from ritmelli.features.queue.state import DeckAsked, Entry, QueueState
from ritmelli.kernel import Outcome, Rejected, Result, State, on
from ritmelli.sources.effects import Hit, TracksFound


@dataclass(frozen=True)
class Requested(Result):
    outcome: str
    title: str | None
    position: int | None


def _picked(state: State, hit: Hit, /) -> Track:
    record = shelved(state, hit.ref.removeprefix("youtube:"))
    if record is None:
        return Track(hit.ref, hit.title, hit.duration, hit.channel, hit.thumb)
    ref = f"shelf:{record.id}"
    return Track(ref, record.title, record.duration, record.channel, record.thumb)


def _asked(state: State, track: Track, title: str, /) -> Outcome[Requested]:
    asked = DeckAsked(track, 0.0, False)
    said = Requested("playing_now", title, None)
    return Outcome(state, events=(asked,), result=said)


def _added(state: State, track: Track, now: bool, /) -> Outcome[Requested]:
    if too_long(track.duration):
        return Outcome(state, rejected=Rejected("request.too_long"))
    if now or state[PlaybackState].status in ("idle", "ended"):
        return _asked(state, track, track.title)
    entry = Entry(
        "", track.ref, track.title, track.duration, track.channel, track.thumb
    )
    state, entry = numbered(state, entry)
    state, at = place(state, entry, False)
    return Outcome(state, result=Requested("queued", track.title, at + 1))


def _queued(state: State, track: Track, now: bool, /) -> Outcome[Requested]:
    items, video = state[QueueState].items, video_of(state, track.ref)
    same = [at for at, each in enumerate(items) if video_of(state, each.ref) == video]
    if not same:
        return _added(state, track, now)
    taken = take(state, items[same[0]].qid) if now else None
    if taken is None:
        said = Requested("already_queued", track.title, same[0] + 1)
        return Outcome(state, result=said)
    return _asked(*taken, track.title)


@on(TracksFound)
def tracks_found(state: State, event: TracksFound, /) -> Outcome[Requested]:
    if not event.hits:
        return Outcome(state, result=Requested("not_found", None, None))
    track = _picked(state, event.hits[0])
    deck = state[PlaybackState]
    deck_video = video_of(state, deck.track.ref) if deck.track else None
    on_deck = deck_video == video_of(state, track.ref)
    if on_deck and deck.status in ("loading", "playing", "paused"):
        going = resumed(state)
        said = Requested("already_playing", track.title, None)
        return Outcome(going.state, effects=going.effects, result=said)
    now = event.of.tag == "now" or deck.status == "paused"
    return _queued(state, track, now)
