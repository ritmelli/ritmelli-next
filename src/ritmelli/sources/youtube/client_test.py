import sys
from pathlib import Path

import pytest

from ritmelli.sources.youtube import client
from ritmelli.sources.youtube.fakes_test import FakeMusic, plant_music, plant_youtube_dl

PLAIN: dict[str, object] = {
    "quiet": True,
    "no_warnings": True,
    "logtostderr": True,
    "js_runtimes": {"deno": {}, "node": {}},
}


def test_one_youtube_dl_serves_the_same_options_in_any_order(
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    made = plant_youtube_dl(monkeypatch, {})
    first = client.ydl({"quiet": True, "noplaylist": True})
    again = client.ydl({"noplaylist": True, "quiet": True})
    assert [first, again] == [made[0], made[0]]
    assert made[0].options == {"quiet": True, "noplaylist": True}


def test_trimmed_keeps_the_fields_the_app_reads_also_of_each_entry() -> None:
    video = {
        "id": "abcdefghijk",
        "title": "Paper Moons",
        "duration": 186,
        "channel": "Lumen Vale",
        "uploader": "Lumen Vale",
        "formats": [{"url": "https://example.com/a"}],
    }
    page = {"id": "page", "title": "Lumen", "entries": [video]}
    short = {key: value for key, value in video.items() if key != "formats"}
    assert client.trimmed(page) == {
        "id": "page",
        "title": "Lumen",
        "duration": None,
        "channel": None,
        "uploader": None,
        "entries": [short],
    }
    assert client.trimmed(video) == short


def test_the_music_client_is_kept_only_once_it_has_a_visitor_id(
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    fakes = (FakeMusic("", {}), FakeMusic("visitor-1", {}))
    plant_music(monkeypatch, *fakes)
    given = [client.music(), client.music(), client.music()]
    assert given == [fakes[0], fakes[1], fakes[1]]


def test_the_options_take_the_tools_the_exe_ships(
    monkeypatch: pytest.MonkeyPatch, tmp_path: Path
) -> None:
    monkeypatch.setattr(sys, "executable", str(tmp_path / "ritmelli.exe"))
    shipped = [tmp_path / "bin", tmp_path / "_internal" / "bin"]
    found = [client.options()]
    for folder in shipped:
        folder.mkdir(parents=True)
        (folder / "deno.exe").touch()
        (folder / "ffmpeg.exe").touch()
        found.append(client.options())
    assert found == [
        PLAIN,
        *(
            PLAIN
            | {
                "js_runtimes": {"deno": {"path": str(folder / "deno.exe")}, "node": {}},
                "ffmpeg_location": str(folder / "ffmpeg.exe"),
            }
            for folder in shipped
        ),
    ]


def test_a_hit_a_duration_and_the_artists_of_a_track() -> None:
    assert client.hit("abcdefghijk", "Paper Moons", 186.0, None) == {
        "ref": "youtube:abcdefghijk",
        "title": "Paper Moons",
        "duration": 186.0,
        "channel": None,
        "thumb": "https://i.ytimg.com/vi/abcdefghijk/mqdefault.jpg",
    }
    assert [client.seconds("3:06"), client.seconds(None)] == [186, None]
    named = {"artists": [{"name": "Lumen Vale"}, {}, {"name": "Paper Moons"}]}
    assert client.artists(named) == "Lumen Vale, Paper Moons"
    assert client.artists({"artists": None}) is None
