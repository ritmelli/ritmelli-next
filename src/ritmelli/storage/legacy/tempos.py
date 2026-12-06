from ritmelli.features.autoplay.state import VideoTempo
from ritmelli.features.library.state import Tempo
from ritmelli.kernel.codec import Json

NAME = "andamentos.json"


def analyzed(data: dict[str, Json], /) -> list[VideoTempo]:
    found: list[VideoTempo] = []
    for video, measure in data.items():
        match measure:
            case {"ini": float() | None as start, "fim": float() | None as end}:
                found.append(VideoTempo(f"youtube:{video}", Tempo(start, end)))
            case _:
                pass
    return found
