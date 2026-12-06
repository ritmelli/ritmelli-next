from ritmelli.features.library.state import VideoLoudness
from ritmelli.kernel.codec import Json

NAME = "sonoridades.json"


def measured(data: dict[str, Json], /) -> list[VideoLoudness]:
    return [
        VideoLoudness(f"youtube:{video}", lufs)
        for video, lufs in data.items()
        if isinstance(lufs, float)
    ]
