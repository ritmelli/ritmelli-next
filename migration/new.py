import json
from collections.abc import Callable
from typing import Any

type Ask = Callable[[str, object], Any]

READERS: dict[str, Callable[[Any], object]] = {
    "deck.title": lambda seen: (
        seen["playback"]["track"] and seen["playback"]["track"]["title"]
    ),
    "deck.status": lambda seen: seen["playback"]["status"],
    "queue.titles": lambda seen: [each["title"] for each in seen["queue"]["items"]],
    "volume": lambda seen: seen["mix"]["volume"],
}


def _state(ask: Ask, /) -> Any:
    lines = iter(ask("/api/events", None))
    while next(lines) != b"event: state\n":
        pass
    return json.loads(next(lines).removeprefix(b"data: "))["state"]


def look(ask: Ask, observe: list[str], /) -> dict[str, object]:
    seen = _state(ask)
    return {name: READERS[name](seen) for name in observe}


def play_queued(ask: Ask, args: dict[str, Any], /) -> int:
    qid = _state(ask)["queue"]["items"][args["position"]]["qid"]
    return ask("/api/command/play_queued", {"qid": qid}).status


def volume(ask: Ask, args: dict[str, Any], /) -> int:
    return ask("/api/command/volume", {"level": args["level"]}).status


ACTIONS: dict[str, Callable[[Ask, dict[str, Any]], int]] = {
    "skip": lambda ask, _: ask("/api/command/skip", {}).status,
    "play_queued": play_queued,
    "volume": volume,
}


def seed(start: dict[str, Any], shelf: list[dict[str, object]], /) -> dict[str, object]:
    titles = {record["id"]: record["title"] for record in shelf}
    deck, *queue = [
        {"ref": f"shelf:{disc}", "title": titles[disc]}
        for disc in [start["deck"], *start["queue"]]
    ]
    items = [{"qid": f"q{n}", **entry} for n, entry in enumerate(queue)]
    return {
        "library": {"shelf": shelf},
        "playback": {"track": deck, "status": "playing"},
        "queue": {"items": items},
        "mix": {},
    }
