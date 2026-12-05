import json
from typing import Protocol

from ritmelli.kernel import Command, Outcome, Rejected, Result, State, message
from ritmelli.kernel.codec import decode, encode


class Filled[R: Result](Protocol):
    def apply(self, state: State, /) -> Outcome[R]: ...


def sent[C: Command](kind: type[C], /) -> C:
    if kind.EXAMPLE is None:
        raise TypeError(f"{kind.__name__} is a shell: it has no example to send.")
    again = decode(kind, json.loads(encode(kind.EXAMPLE)))
    if isinstance(again, Rejected):
        raise TypeError(f"{kind.__name__} does not take its own example: {again}")
    return again


def run[R: Result](start: object, command: Filled[R], /) -> Outcome[R]:
    state = start if isinstance(start, State) else State().put(start)
    again = decode(type(command), json.loads(encode(command)))
    if isinstance(again, Rejected):
        return Outcome(state, rejected=again)
    done = again.apply(state)
    if refused := done.rejected:
        kernel = refused.key.startswith("kernel.")
        owner = "ritmelli.kernel" if kernel else type(command).__module__
        message(owner, refused.key, **refused.params)
    return done
