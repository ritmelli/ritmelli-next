import json
from collections.abc import Callable
from functools import partial
from typing import Any

type Ask = Callable[[str, object], Any]

NO_DATA: dict[str, object] = {}
READERS: dict[str, Callable[[Any], object]] = {
    "deck.title": lambda seen: (
        seen["playback"]["track"] and seen["playback"]["track"]["title"]
    ),
    "deck.status": lambda seen: seen["playback"]["status"],
    "queue.titles": lambda seen: [each["title"] for each in seen["queue"]["items"]],
    "queue.title_set": lambda seen: sorted(
        each["title"] for each in seen["queue"]["items"]
    ),
    "volume": lambda seen: seen["mix"]["volume"],
    "shuffle": lambda seen: seen["queue"]["shuffle"],
    "repeat": lambda seen: seen["playback"]["repeat"],
    "mix.monitor": lambda seen: seen["mix"]["monitor"],
    "mix.monitor_volume": lambda seen: seen["mix"]["monitor_volume"],
    "mix.auto_level": lambda seen: seen["mix"]["auto_level"],
    "mix.ducked": lambda seen: seen["mix"]["ducked"],
    "voice.muted": lambda seen: seen["voice"]["muted"],
    "voice.monitor": lambda seen: seen["voice"]["monitor"],
    "voice.monitor_volume": lambda seen: seen["voice"]["monitor_volume"],
    "reply.title": lambda seen: (seen["reply"].get("data") or NO_DATA).get("title"),
}
COMMANDS = (
    "skip play_queued volume move remove clear shuffle play monitor monitor_volume"
    " auto_level mute voice_monitor voice_monitor_volume duck"
    " pause resume toggle stop previous"
).split()


def _state(ask: Ask, /) -> Any:
    lines = iter(ask("/api/events", None))
    while next(lines) != b"event: state\n":
        pass
    return json.loads(next(lines).removeprefix(b"data: "))["state"]


def look(ask: Ask, observe: list[str], said: object, /) -> dict[str, object]:
    seen = {**_state(ask), "reply": said}
    return {name: READERS[name](seen) for name in observe}


def command(name: str, ask: Ask, args: dict[str, Any], /) -> Any:
    body = {key: args[key] for key in args if key != "position"}
    if "position" in args:
        body["qid"] = _state(ask)["queue"]["items"][args["position"]]["qid"]
    return ask(f"/api/command/{name}", body)


ACTIONS: dict[str, Callable[[Ask, dict[str, Any]], Any]] = {
    **{name: partial(command, name) for name in COMMANDS},
    "enqueue_shelf": partial(command, "enqueue"),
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
        "queue": {"items": items, "next_qid": len(items)},
        "mix": {},
    }
