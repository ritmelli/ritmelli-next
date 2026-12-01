from ritmelli.kernel.codec import Json
from ritmelli.storage.legacy.phones import rows


def test_two_phones_take_the_names_of_the_new_line_and_keep_their_hash() -> None:
    old: Json = [
        {
            "id": "fixture0001",
            "hash": "1" * 64,
            "nome": "Fixture phone one",
            "desde": "2026-01-02T03:04:05",
            "visto": "2026-01-03T04:05:06",
        },
        {
            "id": "fixture0002",
            "hash": "2" * 64,
            "nome": "Fixture phone two",
            "desde": "2026-02-03T04:05:06",
            "visto": "2026-02-04T05:06:07",
        },
    ]
    assert rows(old) == [
        {
            "id": "fixture0001",
            "key_hash": "1" * 64,
            "name": "Fixture phone one",
            "since": "2026-01-02T03:04:05",
            "seen": "2026-01-03T04:05:06",
        },
        {
            "id": "fixture0002",
            "key_hash": "2" * 64,
            "name": "Fixture phone two",
            "since": "2026-02-03T04:05:06",
            "seen": "2026-02-04T05:06:07",
        },
    ]


def test_an_unknown_key_of_a_phone_comes_back_as_it_was() -> None:
    old: Json = {
        "id": "fixture0003",
        "hash": "3" * 64,
        "nome": "Fixture phone three",
        "desde": "2026-03-04T05:06:07",
        "visto": "2026-03-05T06:07:08",
        "unknown": [1, "two"],
    }
    assert rows([old]) == [
        {
            "id": "fixture0003",
            "key_hash": "3" * 64,
            "name": "Fixture phone three",
            "since": "2026-03-04T05:06:07",
            "seen": "2026-03-05T06:07:08",
            "unknown": [1, "two"],
        }
    ]


def test_an_item_short_of_a_field_of_text_or_not_an_object_is_left_out() -> None:
    whole = {
        "id": "fixture0004",
        "hash": "4" * 64,
        "nome": "Fixture phone four",
        "desde": "2026-04-05T06:07:08",
        "visto": "2026-04-06T07:08:09",
    }
    short: list[Json] = [
        {k: v for k, v in whole.items() if k != gone} for gone in whole
    ]
    assert rows([*short, {**whole, "visto": 300}, "fixture0004"]) == []


def test_data_that_is_not_a_list_gives_none() -> None:
    assert rows({"fixture0005": "phone"}) is None
