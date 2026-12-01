import json
from pathlib import Path

import pytest

from ritmelli.kernel.codec import Json
from ritmelli.storage.legacy.library import rows

FIXTURES = Path(__file__).with_name("fixtures")


@pytest.mark.parametrize(
    ("folder", "records"),
    [
        (
            "v0.4.1/Vitrola",
            [
                {
                    "id": "fixture0001",
                    "title": "Canção inventada um (Clipe Oficial)",
                    "file": "fixture0001.webm",
                    "duration": 214,
                    "youtube_id": "fixture0001",
                    "thumb": "https://lh3.googleusercontent.com/fixture0001=w544-h544",
                    "channel": "Canal Inventado",
                    "added": "2026-11-19T21:07:33",
                    "last_position": 83.4,
                    "cover_looked_up": True,
                    "album_title": "Canção inventada um",
                    "album_artist": "Banda Inventada",
                    "video_thumb": "https://i.ytimg.com/vi/fixture0001/mqdefault.jpg",
                    "plays": 7,
                    "quick": True,
                },
                {
                    "id": "fixture0002",
                    "title": "Música de teste dois",
                    "file": "fixture0002.webm",
                    "duration": 187,
                    "youtube_id": "fixture0002",
                    "thumb": "https://i.ytimg.com/vi/fixture0002/mqdefault.jpg",
                    "channel": "Outro Canal Inventado",
                    "added": "2026-11-20T09:41:02",
                    "last_position": 0,
                },
            ],
        ),
        (
            "v0.5.0/Ritmelli",
            [
                {
                    "id": "fixture0003",
                    "title": "Coração de mentira (Vídeo Oficial)",
                    "file": "fixture0003.webm",
                    "duration": 198.4,
                    "youtube_id": "fixture0003",
                    "thumb": "https://lh3.googleusercontent.com/fixture0003=w544-h544",
                    "channel": "Canal Inventado",
                    "added": "2026-11-21T18:12:40",
                    "last_position": 145.7,
                    "lufs": -11.8,
                    "cover_looked_up": True,
                    "album_title": "Coração de mentira",
                    "album_artist": "Trio Inventado",
                    "video_thumb": "https://i.ytimg.com/vi/fixture0003/mqdefault.jpg",
                    "plays": 3,
                    "quick": False,
                },
                {
                    "id": "fixture0004",
                    "title": "Balada número quatro",
                    "file": "fixture0004.webm",
                    "duration": 241,
                    "youtube_id": "fixture0004",
                    "thumb": "https://i.ytimg.com/vi/fixture0004/mqdefault.jpg",
                    "channel": "Outro Canal Inventado",
                    "added": "2026-11-21T19:30:55",
                    "last_position": 0,
                },
            ],
        ),
        (
            "v0.6.0/Ritmelli",
            [
                {
                    "id": "fixture0005",
                    "title": "Pão de queijo à meia-noite (Clipe)",
                    "file": "fixture0005.webm",
                    "duration": 176,
                    "youtube_id": "fixture0005",
                    "thumb": "https://lh3.googleusercontent.com/fixture0005=w544-h544",
                    "channel": "Canal Inventado",
                    "added": "2026-11-23T20:44:19",
                    "last_position": 61.2,
                    "lufs": -9.6,
                    "cover_looked_up": True,
                    "album_title": "Pão de queijo à meia-noite",
                    "album_artist": "Dupla Inventada",
                    "video_thumb": "https://i.ytimg.com/vi/fixture0005/mqdefault.jpg",
                    "plays": 12,
                    "quick": True,
                },
                {
                    "id": "fixture0006",
                    "title": "Forró inventado seis",
                    "file": "fixture0006.webm",
                    "duration": 203,
                    "youtube_id": "fixture0006",
                    "thumb": "https://i.ytimg.com/vi/fixture0006/mqdefault.jpg",
                    "channel": "Outro Canal Inventado",
                    "added": "2026-11-24T08:05:37",
                    "last_position": 0,
                },
            ],
        ),
        (
            "v0.7.0/Ritmelli",
            [
                {
                    "id": "fixture0007",
                    "title": "Ação e reação (Lyric Video)",
                    "file": "fixture0007.webm",
                    "duration": 229,
                    "youtube_id": "fixture0007",
                    "thumb": "https://lh3.googleusercontent.com/fixture0007=w544-h544",
                    "channel": "Canal Inventado",
                    "added": "2026-11-28T20:15:09",
                    "last_position": 30.5,
                    "lufs": -13.1,
                    "cover_looked_up": True,
                    "album_title": "Ação e reação",
                    "album_artist": "Grupo Inventado",
                    "video_thumb": "https://i.ytimg.com/vi/fixture0007/mqdefault.jpg",
                    "plays": 5,
                    "quick": True,
                },
                {
                    "id": "fixture0008",
                    "title": "Sertanejo fictício oito",
                    "file": "fixture0008.webm",
                    "duration": 195,
                    "youtube_id": "fixture0008",
                    "thumb": "https://i.ytimg.com/vi/fixture0008/mqdefault.jpg",
                    "channel": "Outro Canal Inventado",
                    "added": "2026-11-29T22:48:51",
                    "last_position": 0,
                },
            ],
        ),
    ],
)
def test_each_installed_version_gives_its_records_under_the_new_names(
    folder: str, records: list[dict[str, Json]]
) -> None:
    old = FIXTURES / folder / "library" / "library.json"
    assert rows(json.loads(old.read_text(encoding="utf-8"))) == records
