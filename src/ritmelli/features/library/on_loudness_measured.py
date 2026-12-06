from dataclasses import replace

from ritmelli.audio.effects import LoudnessMeasured
from ritmelli.features.library.ops.loudness_for import loudness_for
from ritmelli.features.library.ops.played import played
from ritmelli.features.library.state import LibraryState
from ritmelli.features.playback.state import PlaybackState
from ritmelli.features.queue.ops.retire import VIDEO_KEY
from ritmelli.kernel import Outcome, Result, State, on
from ritmelli.storage.effects import SaveLoudness, SaveShelf


@on(LoudnessMeasured)
def loudness_measured(state: State, event: LoudnessMeasured, /) -> Outcome[Result]:
    track, library = state[PlaybackState].track, state[LibraryState]
    if track is None:
        return Outcome(state)
    record = played(state, track.ref)
    if record is None:
        source, _, key = track.ref.partition(":")
        video = f"youtube:{key}" if source == "shelf" else track.ref
        if source == "shelf" and not VIDEO_KEY.fullmatch(video):
            return Outcome(state)
        loudness = loudness_for(library, video, event.lufs)
        kept = state.put(replace(library, loudness=loudness))
        return Outcome(kept, effects=(SaveLoudness(loudness),))
    shelf = tuple(
        replace(each, lufs=event.lufs) if each is record else each
        for each in library.shelf
    )
    kept = state.put(replace(library, shelf=shelf))
    return Outcome(kept, effects=(SaveShelf(shelf),))
