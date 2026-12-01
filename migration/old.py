import json
from collections.abc import Callable
from functools import partial
from typing import Any

type Ask = Callable[..., Any]

READERS: dict[str, Callable[[Any], object]] = {
    "deck.title": lambda seen: seen["track"] and seen["track"]["title"],
    "deck.status": lambda seen: seen["status"],
    "queue.titles": lambda seen: [each["title"] for each in seen["queue"]],
    "queue.title_set": lambda seen: sorted(each["title"] for each in seen["queue"]),
    "volume": lambda seen: seen["vol"],
    "shuffle": lambda seen: seen["shuffle"],
    "repeat": lambda seen: seen["loop"],
    "mix.monitor": lambda seen: seen["monitor_on"],
    "mix.monitor_volume": lambda seen: seen["mon_vol"],
    "mix.auto_level": lambda seen: seen["volume_auto"],
    "mix.ducked": lambda seen: seen["abaixa"],
    "voice.muted": lambda seen: seen["mic_mute"],
    "voice.monitor": lambda seen: seen["voice_monitor"],
    "voice.monitor_volume": lambda seen: seen["voice_mon_vol"],
    "reply.title": lambda seen: seen["reply"].get("entry", {}).get("title"),
}
PLAYED = {"repeat": "loop", "on_top": "por_cima"}


def _state(ask: Ask, /) -> Any:
    return json.loads(ask("/api/state", None).read())


def look(ask: Ask, observe: list[str], said: object, /) -> dict[str, object]:
    seen = {**_state(ask), "reply": said}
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


def _qid(ask: Ask, args: dict[str, Any], /) -> Any:
    return _state(ask)["queue"][args["position"]]["qid"]


def skip(ask: Ask, _args: dict[str, Any], /) -> Any:
    reply = ask("/api/next", {})
    return ask("/api/stop", {}) if reply.status == 409 else reply


def play_queued(ask: Ask, args: dict[str, Any], /) -> Any:
    return ask("/api/queue/play", {"qid": _qid(ask, args)})


def volume(ask: Ask, args: dict[str, Any], /) -> Any:
    return ask("/api/volume", {"vol": args["level"]})


def move(ask: Ask, args: dict[str, Any], /) -> Any:
    return ask("/api/queue/move", {"qid": _qid(ask, args), "to": args["to"]})


def remove(ask: Ask, args: dict[str, Any], /) -> Any:
    return ask(f"/api/queue/{_qid(ask, args)}", None, "DELETE")


def play(ask: Ask, args: dict[str, Any], /) -> Any:
    return ask("/api/play", {PLAYED.get(key, key): args[key] for key in args})


def setting(name: str, ask: Ask, args: dict[str, Any], /) -> Any:
    (value,) = args.values()
    return ask("/api/settings", {name: value})


ACTIONS: dict[str, Callable[[Ask, dict[str, Any]], Any]] = {
    "skip": skip,
    "play_queued": play_queued,
    "volume": volume,
    "move": move,
    "remove": remove,
    "clear": lambda ask, _: ask("/api/queue", None, "DELETE"),
    "shuffle": partial(setting, "shuffle"),
    "play": play,
    "monitor": partial(setting, "monitor_on"),
    "monitor_volume": partial(setting, "mon_vol"),
    "auto_level": partial(setting, "volume_auto"),
    "mute": partial(setting, "mic_mute"),
    "voice_monitor": partial(setting, "voice_monitor"),
    "voice_monitor_volume": partial(setting, "voice_mon_vol"),
    "duck": lambda ask, args: ask("/api/abaixa", args),
    "pause": lambda ask, _: ask("/api/pause", {}),
    "resume": lambda ask, _: ask("/api/resume", {}),
    "toggle": lambda ask, _: ask("/api/toggle", {}),
    "stop": lambda ask, _: ask("/api/stop", {}),
    "previous": lambda ask, _: ask("/api/prev", {}),
    "enqueue_shelf": lambda ask, args: ask("/api/queue", args),
}
