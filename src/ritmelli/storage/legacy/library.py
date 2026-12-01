"""The records of the old library.json of v0.3.0 to v0.7.0, under the names of the new
line. Read only: the new line never writes the old file."""

from ritmelli.kernel.codec import Json

OLD_NAMES = {
    "last_pos": "last_position",
    "rapido": "quick",
    "capa_procurada": "cover_looked_up",
    "ytm_titulo": "album_title",
    "ytm_artista": "album_artist",
    "thumb_video": "video_thumb",
}


def rows(data: Json, /) -> list[dict[str, Json]] | None:
    if not isinstance(data, list):
        return None
    return [
        {OLD_NAMES.get(name, name): value for name, value in item.items()}
        for item in data
        if isinstance(item, dict)
    ]
