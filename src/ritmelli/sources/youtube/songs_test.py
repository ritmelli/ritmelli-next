from typing import Any

import pytest

from ritmelli.sources.youtube import client, songs
from ritmelli.sources.youtube.fakes_test import FakeMusic, plant_music

LUMEN = "UClumenvale"
PAPER = client.hit("abcdefghijk", "Paper Moons", None, "Lumen Vale")
TOP = {"resultType": "artist", "artists": [{"name": "Lumen Vale", "id": LUMEN}]}


def item(video: str | None, title: str, *artists: str) -> dict[str, Any]:
    named = [{"name": artist} for artist in artists]
    return {"videoId": video, "title": title, "artists": named}


def plant(monkeypatch: pytest.MonkeyPatch, **answers: Any) -> None:
    plant_music(monkeypatch, FakeMusic("visitor-1", answers))


def test_a_suggested_song_with_every_word_of_the_request_wins(
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    glass = client.hit("bcdefghijkl", "Glass Tide", None, "Lumen Vale")
    again = client.hit("cdefghijklm", "Paper Moons", None, "Lumen Vale")
    text = "Paper Moons Lumen Vale"
    plant(monkeypatch, suggestions={text: ([], [glass, PAPER, again])})
    assert songs.find(text, 3) == [PAPER]


def test_a_version_the_request_did_not_say_leaves_the_suggestion_for_the_search(
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    text = "Paper Moons Lumen Vale"
    live = client.hit("cdefghijklm", "Paper Moons (Ao Vivo)", None, "Lumen Vale")
    found = [{"resultType": "song", **item("abcdefghijk", "Paper Moons", "Lumen Vale")}]
    plant(monkeypatch, suggestions={text: ([], [live])}, search={text: found})
    assert songs.find(text, 3) == [PAPER]


def test_only_a_suggested_artist_gives_the_most_played_of_its_page_if_it_has_any(
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    glass = item("bcdefghijkl", "Glass Tide", "Lumen Vale", "Kip Ash")
    played = [
        item(None, "Lost Tide", "Lumen Vale"),
        glass | {"duration_seconds": 201},
        item("abcdefghijk", "Paper Moons"),
        item("cdefghijklm", "Tide Song", "Lumen Vale"),
    ]
    page = {"name": "Lumen Vale", "songs": {"results": played}}
    found = [{"resultType": "song", **item("abcdefghijk", "Paper Moons", "Kip Ash")}]
    plant(
        monkeypatch,
        suggestions={
            "lumen": ([("Lumen Vale", LUMEN)], []),
            "Kip Ash": ([("Kip Ash", "UCkipash")], []),
        },
        artist={LUMEN: page, "UCkipash": {"name": "Kip Ash", "songs": {}}},
        search={"Kip Ash": found},
    )
    assert songs.find("lumen", 2) == [
        client.hit("bcdefghijkl", "Glass Tide", 201, "Lumen Vale, Kip Ash"),
        PAPER,
    ]
    assert songs.find("Kip Ash", 2) == [PAPER | {"channel": "Kip Ash"}]


def test_an_artist_with_a_song_or_a_page_of_another_name_goes_to_the_search(
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    text = "Lumen Vale Paper Moons"
    clip = item("bcdefghijkl", "Paper Moons (Official Video)", "Lumen Vale")
    found = [
        TOP,
        {"resultType": "album", "title": "Paper Moons"},
        {"resultType": "video", **clip},
        {"resultType": "song", **item("abcdefghijk", "Paper Moons", "Lumen Vale")},
    ]
    plant(
        monkeypatch,
        suggestions={
            text: ([("Lumen Vale", LUMEN)], []),
            "Glass": ([("Glass", "UCglass")], []),
        },
        search={text: found, "Glass": []},
        artist={"UCglass": {"name": "Lumen Vale"}},
    )
    clipped = client.hit("bcdefghijkl", clip["title"], None, "Lumen Vale")
    assert songs.find(text, 3) == [clipped, PAPER]
    assert songs.find("Glass", 3) == []


def test_a_suggestion_that_raises_leaves_the_answer_to_the_search(
    monkeypatch: pytest.MonkeyPatch, capsys: pytest.CaptureFixture[str]
) -> None:
    found = [
        {"resultType": "song", **item("abcdefghijk", "Paper Moons", "Lumen Vale")},
        {"resultType": "video", **item("bcdefghijkl", "Glass Tide", "Lumen Vale")},
    ]
    failed = RuntimeError("Server returned HTTP 503: Service Unavailable.")
    plant(monkeypatch, suggestions={"Lumen Vale": failed}, search={"Lumen Vale": found})
    assert songs.find("Lumen Vale", 1) == [PAPER]
    assert capsys.readouterr().err == (
        "songs: no suggestion (Server returned HTTP 503: Service Unavailable.),"
        " so the search alone\nsongs: by the search: Paper Moons\n"
    )


def test_a_longer_list_leaves_the_suggestion_for_the_artist_at_the_top(
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    played = [item(f"abcdefghij{n}", f"Lumen {n}", "Lumen Vale") for n in range(5)]
    plant(
        monkeypatch,
        suggestions={"Lumen Vale": ([], [PAPER])},
        search={"Lumen Vale": [TOP]},
        artist={LUMEN: {"name": "Lumen Vale", "songs": {"results": played}}},
    )
    assert songs.find("Lumen Vale", 4) == [
        client.hit(f"abcdefghij{n}", f"Lumen {n}", None, "Lumen Vale") for n in range(4)
    ]
