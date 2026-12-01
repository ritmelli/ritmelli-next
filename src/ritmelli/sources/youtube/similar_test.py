import pytest

from ritmelli.sources.youtube import client, similar
from ritmelli.sources.youtube.fakes_test import FakeMusic, plant_music, plant_youtube_dl

SEED = "abcdefghijk"
MIX = f"https://www.youtube.com/watch?v={SEED}&list=RD{SEED}"


def radio_track(video: str, length: str | None, kind: str | None) -> dict[str, object]:
    return {
        "videoId": video,
        "title": "Paper Moons",
        "length": length,
        "artists": [{"name": "Lumen Vale"}, {"name": "Ash Pine"}],
        "videoType": kind,
    }


def from_radio(video: str, seconds: int, kind: str | None) -> dict[str, object]:
    hit = client.hit(video, "Paper Moons", seconds, "Lumen Vale, Ash Pine")
    return {"hit": hit, "kind": kind}


def mix_entry(video: str, duration: float | None) -> dict[str, object]:
    return {"id": video, "title": "Glass Tide", "duration": duration, "channel": "Ash"}


def from_mix(video: str, duration: float) -> dict[str, object]:
    return {"hit": client.hit(video, "Glass Tide", duration, "Ash"), "kind": None}


def plant_radio(monkeypatch: pytest.MonkeyPatch, radio: object) -> FakeMusic:
    music = FakeMusic("visitor-1", {"radio": {SEED: radio}})
    plant_music(monkeypatch, music)
    return music


def test_the_radio_gives_its_tracks_with_their_kind_asked_by_id_or_by_link(
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    kinds = ("MUSIC_VIDEO_TYPE_ATV", "MUSIC_VIDEO_TYPE_OMV", "MUSIC_VIDEO_TYPE_UGC")
    tracks = [radio_track(f"bcdefghijk{n}", "3:06", kinds[n]) for n in range(3)]
    plant_radio(monkeypatch, {"tracks": tracks})
    plant_youtube_dl(monkeypatch, {})
    found = [
        from_radio(f"bcdefghijk{n}", 186, kind)
        for n, kind in enumerate(("song", "video", "upload"))
    ]
    targets = (SEED, f"https://youtu.be/{SEED}")
    assert [similar.find(target, 50, 60.0, 600.0) for target in targets] == [found] * 2


def test_an_empty_radio_goes_to_the_mix_and_a_seed_with_no_mix_gives_none(
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    plant_radio(monkeypatch, {"tracks": []})
    seed_alone = mix_entry(SEED, 200.0)
    made = plant_youtube_dl(monkeypatch, {MIX: seed_alone})
    assert similar.find(SEED, 50, 60.0, 600.0) == []
    flat = {"extract_flat": "in_playlist", "playlistend": 50}
    chosen = client.options() | flat | {"compat_opts": set[str]()}
    assert [(fake.options, fake.downloads) for fake in made] == [(chosen, [False])]


def test_a_failed_radio_goes_to_the_mix_and_says_why(
    monkeypatch: pytest.MonkeyPatch, capsys: pytest.CaptureFixture[str]
) -> None:
    offline = (
        "HTTPSConnectionPool(host='music.youtube.com', port=443): Max retries exceeded"
        " with url: /youtubei/v1/next?alt=json (Caused by NameResolutionError("
        "\"HTTPSConnection(host='music.youtube.com', port=443): Failed to resolve"
        " 'music.youtube.com' ([Errno 11001] getaddrinfo failed)\"))"
    )
    plant_radio(monkeypatch, ConnectionError(offline))
    plant_youtube_dl(monkeypatch, {MIX: {"entries": [mix_entry("cdefghijkl0", 200.0)]}})
    assert similar.find(SEED, 50, 60.0, 600.0) == [from_mix("cdefghijkl0", 200.0)]
    assert capsys.readouterr().err == (
        f"similar: the YouTube Music radio of {SEED} failed ({offline[:160]});"
        " using the YouTube Mix\n"
    )


def test_a_radio_with_no_track_in_the_window_goes_to_the_mix(
    monkeypatch: pytest.MonkeyPatch, capsys: pytest.CaptureFixture[str]
) -> None:
    compilations = [radio_track("bcdefghijk0", "1:02:03", None)]
    plant_radio(monkeypatch, {"tracks": compilations})
    entries = [
        mix_entry(SEED, 200.0),
        mix_entry("cdefghijkl1", None),
        mix_entry("cdefghijkl2", 30.0),
        mix_entry("cdefghijkl3", 250.0),
    ]
    plant_youtube_dl(monkeypatch, {MIX: {"entries": entries}})
    assert similar.find(SEED, 50, 60.0, 600.0) == [from_mix("cdefghijkl3", 250.0)]
    assert capsys.readouterr().err == (
        f"similar: the YouTube Music radio of {SEED} gave no track that fits;"
        " using the YouTube Mix\n"
    )


def test_the_seed_a_track_with_no_duration_and_those_out_of_the_window_leave(
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    lengths = {
        SEED: "3:00",
        "bcdefghijk0": None,
        "bcdefghijk1": "0:59",
        "bcdefghijk2": "10:01",
        "bcdefghijk3": "1:00",
        "bcdefghijk4": "10:00",
    }
    tracks = [radio_track(video, length, None) for video, length in lengths.items()]
    plant_radio(monkeypatch, {"tracks": tracks})
    plant_youtube_dl(monkeypatch, {})
    assert similar.find(SEED, 50, 60.0, 600.0) == [
        from_radio("bcdefghijk3", 60, None),
        from_radio("bcdefghijk4", 600, None),
    ]


def test_the_count_bounds_the_tracks_and_reaches_the_radio(
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    tracks = [radio_track(f"bcdefghijk{n}", "3:06", None) for n in range(3)]
    music = plant_radio(monkeypatch, {"tracks": tracks})
    plant_youtube_dl(monkeypatch, {})
    assert similar.find(SEED, 2, 60.0, 600.0) == [
        from_radio(f"bcdefghijk{n}", 186, None) for n in range(2)
    ]
    assert music.radios == [{"videoId": SEED, "radio": True, "limit": 2}]
