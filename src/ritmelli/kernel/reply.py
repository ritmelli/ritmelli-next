import threading
from collections.abc import Callable
from concurrent.futures import Future
from typing import Any

from ritmelli.kernel.constant import Constant
from ritmelli.kernel.effect import Effect
from ritmelli.kernel.roles import Role

KEPT = Constant(
    64,
    "replies",
    why="A remote caller that sends a request again after it reconnects gets the reply"
    " it missed, so a skip sent twice skips once.",
)


def finish[R](reply: Future[R] | None, value: R, /) -> None:
    if reply is not None and not reply.done():
        reply.set_result(value)


def expire(reply: Future[Any], seconds: float, then: Callable[[], None], /) -> None:
    timer = threading.Timer(seconds, then)
    reply.add_done_callback(lambda _: timer.cancel())
    timer.start()


class Replies[R]:
    def __init__(self) -> None:
        self._waiting: dict[int, tuple[Effect, Future[R]]] = {}
        self._kept: dict[str, Future[R]] = {}

    def joined(self, role: Role, request_id: str, reply: Future[R], /) -> bool:
        kept = role is Role.REMOTE and request_id != ""
        first = self._kept.setdefault(request_id, reply) if kept else reply
        if len(self._kept) > int(KEPT):
            del self._kept[next(iter(self._kept))]
        if first is not reply:
            first.add_done_callback(lambda done: reply.set_result(done.result()))
        return first is not reply

    def wait(self, effect: Effect, reply: Future[R], /) -> None:
        self._waiting[id(effect)] = (effect, reply)

    def take(self, effect: object, /) -> Future[R] | None:
        return self._waiting.pop(id(effect), (None, None))[1]
