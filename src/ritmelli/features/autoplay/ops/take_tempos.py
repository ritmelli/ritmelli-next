from collections.abc import Iterable
from dataclasses import replace

from ritmelli.features.autoplay.state import VideoTempo
from ritmelli.features.library.state import Record


def take_tempos(
    shelf: tuple[Record, ...], analyzed: Iterable[VideoTempo], /
) -> tuple[Record, ...]:
    tempo_of = {each.ref.removeprefix("youtube:"): each.tempo for each in analyzed}
    return tuple(
        replace(each, tempo=tempo_of[each.youtube_id])
        if each.tempo is None and each.youtube_id in tempo_of
        else each
        for each in shelf
    )
