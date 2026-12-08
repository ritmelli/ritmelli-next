from ritmelli.features.autoplay.ops.left_out import left_out
from ritmelli.features.autoplay.ops.songs import held_songs, songs
from ritmelli.features.autoplay.ops.swap import swapped
from ritmelli.features.autoplay.ops.tempo_of import tempo_of
from ritmelli.features.autoplay.state import AutoplayState
from ritmelli.features.autoplay.tuning import NEXT_HOUR
from ritmelli.features.library.state import LibraryState
from ritmelli.features.playback.state import PlaybackState, Track
from ritmelli.features.queue.ops.retire import VIDEO_KEY
from ritmelli.features.queue.ops.video_of import video_of
from ritmelli.features.queue.state import Entry, QueueState
from ritmelli.kernel import State


def _video(state: State, item: Track | Entry, /) -> str:
    found = video_of(state, item.ref)
    return found if VIDEO_KEY.fullmatch(found) else f"youtube:{item.video}"


def _active_seed(state: State, played: tuple[Track, ...], /) -> str | None:
    titles = (
        track.seed_title if track.similar else track.title
        for track in played
        if VIDEO_KEY.fullmatch(_video(state, track))
    )
    return next((title for title in titles if title is not None), None)


def _fallback_seed(state: State, base: str, played: tuple[Track, ...], /) -> str | None:
    shelved = next(
        (
            record.title
            for record in state[LibraryState].shelf
            if f"youtube:{record.youtube_id}" == base
        ),
        None,
    )
    last = state[AutoplayState].last_similar
    if shelved is not None and (
        base not in state[QueueState].played
        or any(
            not track.similar
            and (video := _video(state, track)) != last
            and VIDEO_KEY.fullmatch(video)
            for track in played
        )
    ):
        return shelved
    return next(
        (track.seed_title for track in played if track.seed_title is not None),
        shelved,
    )


def _seed_title(state: State, /) -> str | None:
    autoplay = state[AutoplayState]
    base = autoplay.found_of
    if base is None:
        return None
    deck, queue = state[PlaybackState].track, state[QueueState]
    played: tuple[Track, ...] = (
        *((deck,) if deck is not None else ()),
        *reversed(queue.history),
    )
    found = {each.hit.ref for each in autoplay.found}
    radio = found | {
        base,
        *(
            each.track.ref
            for each in autoplay.looked_up
            if each.ref in found and each.track is not None
        ),
    }
    queued = next(
        (
            each.seed_title
            for each in reversed(queue.items)
            if each.seed_title is not None
            and (each.ref in radio or _video(state, each) in radio)
        ),
        None,
    )
    if base == autoplay.last_similar and queued is None:
        return _active_seed(state, played)
    for each in (*played, *queue.items):
        if _video(state, each) == base:
            return each.seed_title if each.similar else each.title
    return queued if queued is not None else _fallback_seed(state, base, played)


def _listed(state: State, /) -> list[tuple[str, Entry]]:
    autoplay = state[AutoplayState]
    known = {each.ref: each.track for each in autoplay.looked_up}
    seed = _seed_title(state)
    listed: list[tuple[str, Entry]] = []
    for each in autoplay.found:
        hit = each.hit
        entry = Entry(
            "",
            hit.ref,
            hit.title,
            hit.duration,
            hit.channel,
            hit.thumb,
            similar=True,
            kind=each.kind,
            tempo=tempo_of(state, hit.ref),
            seed_title=seed,
        )
        listed.append((hit.ref, swapped(state, entry, known.get(hit.ref))))
    return listed


def places(state: State, /) -> dict[str, int]:
    backwards = [*enumerate(_listed(state))][::-1]
    return {ref: at for at, (video, entry) in backwards for ref in (video, entry.ref)}


def left_to_add(state: State, /) -> list[Entry]:
    out, held, free = left_out(state), held_songs(state), list[Entry]()
    for video, entry in _listed(state):
        keys = songs(entry)
        if not {video, entry.ref} & out and held.isdisjoint(keys):
            free.append(entry)
            held.update(keys)
        out |= {video, entry.ref}
    return free


def next_hour(state: State, block: tuple[Entry, ...], room: int, /) -> list[Entry]:
    place, free = places(state), left_to_add(state)
    pool = sorted([*block, *free], key=lambda each: place.get(each.ref, -1))
    taken, total = list[Entry](), 0.0
    for each in pool:
        if len(taken) >= room and total >= NEXT_HOUR:
            break
        taken.append(each)
        total += each.duration or 0.0
    return taken
