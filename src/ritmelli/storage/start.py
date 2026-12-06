from collections.abc import Sequence
from pathlib import Path
from typing import NamedTuple

from ritmelli.kernel import State
from ritmelli.storage.album_tracks import run as album_tracks
from ritmelli.storage.loudness import run as loudness
from ritmelli.storage.phones import run as phones
from ritmelli.storage.settings import run as settings
from ritmelli.storage.shelf import run as shelf
from ritmelli.storage.tempos import run as tempos


class Start(NamedTuple):
    state: State
    notes: tuple[str, ...]


def load(slices: Sequence[type[object]], folder: Path, /) -> Start:
    state, notes = settings.opened(folder, slices, State())
    state, shelf_notes = shelf.opened(folder, state)
    state, phone_notes = phones.opened(folder, state)
    state, album_notes = album_tracks.opened(folder, state)
    state, loudness_notes = loudness.opened(folder, state)
    state, tempo_notes = tempos.opened(folder, state)
    return Start(
        state,
        notes + shelf_notes + phone_notes + album_notes + loudness_notes + tempo_notes,
    )
