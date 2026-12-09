from dataclasses import replace

from ritmelli.features.autoplay.ops.take_tempos import take_tempos
from ritmelli.features.autoplay.state import AutoplayState
from ritmelli.features.library.state import LibraryState, Record
from ritmelli.features.playback.ops.positioned import positioned
from ritmelli.features.playback.ops.record_track import record_track
from ritmelli.features.playback.state import Anchor, PlaybackState, SwapAsked, Track
from ritmelli.features.queue.state import DeckAsked
from ritmelli.kernel import Outcome, Result, State, on
from ritmelli.sources.effects import Downloaded
from ritmelli.storage.effects import AudioFile, SaveShelf


@on(Downloaded)
def downloaded(state: State, event: Downloaded, /) -> Outcome[Result]:
    hit, library = event.hit, state[LibraryState]
    source, _, video = hit.ref.partition(":")
    youtube_id = video if source == "youtube" else None
    record = Record(
        video, hit.title, hit.duration, youtube_id, hit.thumb, hit.channel, event.added
    )
    others = (each for each in library.shelf if each.id != video)
    shelf = (*others, *take_tempos((record,), state[AutoplayState].analyzed))
    downloads = tuple(
        replace(each, status="done", progress=1.0, record_id=video, label=hit.title)
        if each.id == event.of.job
        else each
        for each in library.downloads
    )
    state = state.put(replace(library, shelf=shelf, downloads=downloads))
    deck, autoplay = state[PlaybackState].track, state[AutoplayState]
    if (
        deck is not None
        and deck.ref == event.of.ref
        and not deck.similar
        and autoplay.found_of == hit.ref
    ):
        state = state.put(replace(autoplay, seed_title=hit.title))
    saved = SaveShelf(shelf, (AudioFile(video, event.file),))
    track = record_track(state, record)
    on_air = positioned(state)
    if on_air is not None and on_air.ref == event.of.ref:
        return Outcome(state, effects=(saved,), events=(SwapAsked(video),))
    match state[PlaybackState]:
        case PlaybackState(
            track=Track(ref, similar=similar, seed_title=seed_title),
            status="loading",
            repeat=repeat,
            anchor=Anchor(seconds=at),
        ) if ref == event.of.ref:
            asked = DeckAsked(
                replace(track, similar=similar, seed_title=seed_title), at, repeat
            )
            return Outcome(state, effects=(saved,), events=(asked,))
        case _:
            return Outcome(state, effects=(saved,))
