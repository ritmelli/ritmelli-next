from dataclasses import dataclass

from ritmelli.kernel import Effect, Event


@dataclass(frozen=True)
class Post(Effect):
    url: str
    body: bytes


@dataclass(frozen=True)
class Posted(Event):
    of: Post
    status: int


@dataclass(frozen=True)
class PostFailed(Event):
    of: Post
    reason: str
