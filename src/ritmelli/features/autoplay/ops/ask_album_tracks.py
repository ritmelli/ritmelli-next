from dataclasses import replace

from ritmelli.features.autoplay.ops.unmeasured import hour_ahead
from ritmelli.features.autoplay.state import AlbumTracksAsked, AutoplayState
from ritmelli.features.autoplay.tuning import ALBUM_LOOKUPS_AT_ONCE
from ritmelli.features.queue.state import QueueState
from ritmelli.kernel import Outcome, Result, State
from ritmelli.sources.effects import FindAlbumTrack, Similar


def wanted_lookups(state: State, /) -> set[str]:
    if not state[AutoplayState].on:
        return set()
    queued = {each.ref for each in state[QueueState].items if each.similar}
    return queued | {each.ref for each in hour_ahead(state)}


def next_album_lookups(state: State, /) -> Outcome[Result]:
    autoplay = state[AutoplayState]
    room = int(ALBUM_LOOKUPS_AT_ONCE) - len(autoplay.looking_up)
    wanted = wanted_lookups(state)
    skip = (
        {each.ref for each in autoplay.looked_up}
        | {each.hit.ref for each in autoplay.failed_lookups}
        | set(autoplay.looking_up)
    )
    by_ref: dict[str, Similar] = {}
    for each in autoplay.found:
        if each.kind != "song" and each.hit.ref in wanted - skip:
            by_ref.setdefault(each.hit.ref, each)
    hits = [*by_ref.values()][:room]
    if not hits:
        return Outcome(state)
    asked = tuple(FindAlbumTrack(each.hit, each.kind) for each in hits)
    looking = (*autoplay.looking_up, *(each.hit.ref for each in hits))
    return Outcome(state.put(replace(autoplay, looking_up=looking)), effects=asked)


def ask_album_tracks(ordered: Outcome[Result], /) -> tuple[AlbumTracksAsked, ...]:
    return (AlbumTracksAsked(ordered.effects),) if ordered.effects else ()
