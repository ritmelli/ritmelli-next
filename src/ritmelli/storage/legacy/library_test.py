import json

from ritmelli.kernel.codec import Json
from ritmelli.storage.legacy.library import rows


def test_each_old_name_of_a_record_takes_the_name_of_the_new_line() -> None:
    old: Json = [
        {
            "id": "fixture0001",
            "title": "Canção",
            "last_pos": 83.4,
            "rapido": True,
            "capa_procurada": True,
            "ytm_titulo": "Canção do álbum",
            "ytm_artista": "Banda",
            "thumb_video": "fixture0001-video.jpg",
        }
    ]
    assert rows(old) == [
        {
            "id": "fixture0001",
            "title": "Canção",
            "last_position": 83.4,
            "quick": True,
            "cover_looked_up": True,
            "album_title": "Canção do álbum",
            "album_artist": "Banda",
            "video_thumb": "fixture0001-video.jpg",
        }
    ]


def test_the_file_and_each_unknown_key_come_back_with_the_type_they_had() -> None:
    record: dict[str, Json] = {
        "id": "fixture0002",
        "file": "fixture0002.webm",
        "duration": 181,
        "plays": 3,
        "unknown": [1, 1.5, "two", False, None, {"deep": True}],
    }
    kept = json.dumps(rows([record]), sort_keys=True)
    assert kept == json.dumps([record], sort_keys=True)


def test_data_that_is_not_a_list_gives_none() -> None:
    assert rows({"id": "fixture0003", "title": "Three"}) is None


def test_an_item_that_is_not_an_object_is_left_out() -> None:
    record: dict[str, Json] = {"id": "fixture0004", "title": "Four"}
    assert rows(["fixture0003", record]) == [record]
