import http.client
import ssl
import urllib.request

import certifi

from ritmelli.kernel import Constant, Emit, runs
from ritmelli.ports.http.effects import Post, Posted, PostFailed

TIMEOUT = Constant(10.0, "s", why="A post that hangs holds the general rail.")


def tls() -> ssl.SSLContext:
    context = ssl.create_default_context()
    context.load_verify_locations(cafile=certifi.where())
    return context


@runs(Post, rail="general")
def post(effect: Post, emit: Emit, /) -> None:
    request = urllib.request.Request(effect.url, data=effect.body)
    try:
        with urllib.request.urlopen(request, timeout=TIMEOUT, context=tls()) as reply:
            status: int = reply.status
    except (OSError, http.client.HTTPException) as error:
        emit(PostFailed(effect, str(error)))
    else:
        emit(Posted(effect, status))
