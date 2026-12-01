from typing import Any

import pytest

from ritmelli.sources.youtube import client


class FakeYoutubeDL:
    def __init__(self, infos: dict[str, Any], options: dict[str, Any]) -> None:
        self.infos = infos
        self.options = options
        self.downloads: list[bool] = []
        options["compat_opts"] = set[str]()

    def extract_info(self, url: str, download: bool) -> Any:
        self.downloads.append(download)
        info = self.infos[url]
        if isinstance(info, Exception):
            raise info
        return info


class FakeMusic:
    def __init__(self, visitor: str, answers: dict[str, dict[str, Any]]) -> None:
        self.headers = {"X-Goog-Visitor-Id": visitor}
        self.answers = answers

    def search(self, query: str, **_: object) -> Any:
        return self.answers["search"][query]

    def get_watch_playlist(self, videoId: str, **_: object) -> Any:
        return self.answers["radio"][videoId]

    def get_artist(self, channelId: str) -> Any:
        return self.answers["artist"][channelId]

    def suggestions(self, text: str) -> Any:
        return self.answers["suggestions"][text]


def plant_youtube_dl(
    monkeypatch: pytest.MonkeyPatch, infos: dict[str, Any]
) -> list[FakeYoutubeDL]:
    made: list[FakeYoutubeDL] = []

    def build(options: dict[str, Any]) -> FakeYoutubeDL:
        made.append(FakeYoutubeDL(infos, options))
        return made[-1]

    monkeypatch.setattr(client, "YoutubeDL", build)
    monkeypatch.setattr(client, "kept_ydls", {})
    return made


def plant_music(monkeypatch: pytest.MonkeyPatch, *fakes: FakeMusic) -> None:
    monkeypatch.setattr(client, "Music", iter(fakes).__next__)
    monkeypatch.setattr(client, "kept_music", None)
