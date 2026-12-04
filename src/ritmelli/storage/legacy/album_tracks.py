from ritmelli.features.autoplay.state import VideoAlbumTrack
from ritmelli.kernel.codec import Json
from ritmelli.sources.effects import AlbumTrack

NAME = "versoes_audio.json"


def looked_up(data: dict[str, Json], /) -> list[VideoAlbumTrack]:
    found: list[VideoAlbumTrack] = []
    for video, version in data.items():
        match version:
            case None:
                found.append(VideoAlbumTrack(f"youtube:{video}", None))
            case {
                "youtube_id": str(ref),
                "title": str(title),
                "channel": str() | None as artist,
                "duration": int() | None as duration,
            }:
                track = AlbumTrack(f"youtube:{ref}", title, artist, None, duration)
                found.append(VideoAlbumTrack(f"youtube:{video}", track))
            case _:
                pass
    return found
