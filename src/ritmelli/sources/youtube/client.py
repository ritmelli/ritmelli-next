import json
import sys
from collections.abc import Mapping
from functools import reduce
from pathlib import Path
from typing import Any

from yt_dlp import YoutubeDL
from ytmusicapi import YTMusic

from ritmelli.sources.youtube import ids

FIELDS = ("id", "title", "duration", "channel", "uploader")


class Music(YTMusic):
    pass


kept_ydls: dict[str, YoutubeDL] = {}
kept_music: Music | None = None


def seconds(text: object) -> int | None:
    try:
        parts = [int(part) for part in str(text).split(":")]
    except ValueError:
        return None
    return reduce(lambda total, part: total * 60 + part, parts)


def artists(item: Mapping[str, Any]) -> str | None:
    names = [each["name"] for each in item.get("artists") or () if each.get("name")]
    return ", ".join(names) or None


def hit(
    video: str, title: str, duration: float | None, channel: str | None
) -> dict[str, str | float | None]:
    return {
        "ref": f"youtube:{video}",
        "title": title,
        "duration": duration,
        "channel": channel,
        "thumb": ids.thumb(video),
    }


def _shipped(name: str) -> str | None:
    app = Path(sys.executable).parent
    places = (app / "_internal" / "bin" / name, app / "bin" / name)
    return next((str(place) for place in places if place.is_file()), None)


def options() -> dict[str, Any]:
    deno = {"path": path} if (path := _shipped("deno.exe")) else {}
    chosen: dict[str, Any] = {
        "quiet": True,
        "no_warnings": True,
        "logtostderr": True,
        "js_runtimes": {"deno": deno, "node": {}},
    }
    if ffmpeg := _shipped("ffmpeg.exe"):
        chosen["ffmpeg_location"] = ffmpeg
    return chosen


def ydl(chosen: Mapping[str, Any]) -> YoutubeDL:
    key = json.dumps(chosen, sort_keys=True)
    if key not in kept_ydls:
        kept_ydls[key] = YoutubeDL(json.loads(key))
    return kept_ydls[key]


def trimmed(info: Mapping[str, Any]) -> dict[str, Any]:
    kept = {field: info.get(field) for field in FIELDS}
    if info.get("entries") is not None:
        kept["entries"] = [trimmed(entry) for entry in info["entries"]]
    return kept


def music() -> Music:
    global kept_music
    if kept_music is None:
        made = Music()
        if not made.headers.get("X-Goog-Visitor-Id"):
            return made
        kept_music = made
    return kept_music


def forget() -> None:
    global kept_music
    kept_ydls.clear()
    kept_music = None
