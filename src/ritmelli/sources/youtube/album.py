import re
from collections.abc import Mapping
from typing import Any

from ritmelli.kernel import Constant
from ritmelli.sources.youtube import client, ids, words

UNCOUNTED = frozenset(
    "official oficial video videoclipe music musica audio lyrics lyric letra clipe"
    " clip hd 4k visualizer mv x e y and".split()
)
CREDIT = re.compile(r"\b(?:ft|feat|featuring|prod)\b")
BRACKET = re.compile(r"[(\[\u3010)\]\u3011]")
BRACKETED = re.compile(r"[(\[\u3010]([^)\]\u3011]*)[)\]\u3011]")
SEPARATOR = re.compile(r"\s[-\u2012\u2013\u2014|]\s|\|")
WORD = re.compile(r"\w+")
SIZE = re.compile(r"=w\d+-h\d+")
SEARCHED = Constant(
    3,
    "songs",
    why="As many songs as v0.7.0 read: when a video has an album track,"
    " the search gives it among the first.",
)
SHORTER = Constant(
    150, "s", why="A clip carries an intro and an ending that its album track lacks."
)
LONGER = Constant(20, "s", why="An album track is never much longer than its video.")
COVER = Constant(
    544, "px", why="As large a cover as v0.7.0 showed. Its address serves any size."
)


def find(hit: Mapping[str, Any], kind: str | None) -> dict[str, Any] | None:
    if not hit["duration"]:
        return None
    songs = client.music().search(
        _query(hit, kind), filter="songs", limit=int(SEARCHED)
    )
    same = (
        song
        for song in songs[: int(SEARCHED)]
        if ids.VIDEO_ID.match(song["videoId"] or "") and _same(hit, song)
    )
    track = next(same, None)
    if track is None:
        return None
    return {
        "ref": f"youtube:{track['videoId']}",
        "title": track["title"],
        "artist": client.artists(track),
        "cover": _cover(track),
        "duration": track["duration_seconds"],
    }


def _words(text: str) -> set[str]:
    parts = SEPARATOR.split(BRACKET.sub(" | ", words.plain(text)))
    credited = (WORD.findall(CREDIT.split(part)[0]) for part in parts)
    return {word for found in credited for word in found if word not in UNCOUNTED}


def _query(hit: Mapping[str, Any], kind: str | None) -> str:
    title = BRACKETED.sub(
        lambda found: found[0] if _words(found[1]) else " ", hit["title"]
    )
    channel = hit["channel"] or ""
    if kind != "upload" and _words(channel) - _words(title):
        title = f"{channel} {title}"
    return " ".join(title.split())


def _same(hit: Mapping[str, Any], track: Mapping[str, Any]) -> bool:
    title = _words(track["title"])
    video = _words(hit["title"])
    artist = _words(client.artists(track) or "")
    channel = _words(hit["channel"] or "")
    length = track.get("duration_seconds")
    return bool(
        title
        and title <= video
        and video - title <= artist | channel
        and artist & (video | channel)
        and length
        and hit["duration"] - SHORTER <= length <= hit["duration"] + LONGER
    )


def _cover(track: Mapping[str, Any]) -> str | None:
    if not track["thumbnails"]:
        return None
    largest = max(track["thumbnails"], key=lambda each: each["width"])
    return SIZE.sub(f"=w{int(COVER)}-h{int(COVER)}", largest["url"])
