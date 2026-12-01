import json
from collections.abc import Callable
from typing import Any

type Ask = Callable[[str, object], Any]

READERS: dict[str, Callable[[Any], object]] = {
    "deck.title": lambda seen: seen["track"] and seen["track"]["title"],
    "deck.status": lambda seen: seen["status"],
    "queue.titles": lambda seen: [each["title"] for each in seen["queue"]],
    "volume": lambda seen: seen["vol"],
}


def _state(ask: Ask, /) -> Any:
    return json.loads(ask("/api/state", None).read())


def look(ask: Ask, observe: list[str], /) -> dict[str, object]:
    seen = _state(ask)
    return {name: READERS[name](seen) for name in observe}


def setup(ask: Ask, start: dict[str, Any], /) -> None:
    asked = [("/api/play", {"id": start["deck"], "por_cima": False})]
    for path, body in asked + [("/api/queue", {"id": disc}) for disc in start["queue"]]:
        reply = ask(path, body)
        said = json.loads(reply.read())
        if (reply.status, said.get("por_cima")) != (200, None):
            raise RuntimeError(
                f"the old app answered {path} with {reply.status} {said}"
            )


def skip(ask: Ask, _args: dict[str, Any], /) -> int:
    status = ask("/api/next", {}).status
    return ask("/api/stop", {}).status if status == 409 else status


def play_queued(ask: Ask, args: dict[str, Any], /) -> int:
    qid = _state(ask)["queue"][args["position"]]["qid"]
    return ask("/api/queue/play", {"qid": qid}).status


def volume(ask: Ask, args: dict[str, Any], /) -> int:
    return ask("/api/volume", {"vol": args["level"]}).status


ACTIONS: dict[str, Callable[[Ask, dict[str, Any]], int]] = {
    "skip": skip,
    "play_queued": play_queued,
    "volume": volume,
}
