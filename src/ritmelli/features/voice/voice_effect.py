"""Choose the voice effect. An id that is not in the list of effects refuses, and so
does an effect the filter refuses. Not saved: the app starts with no effect.
In v0.7.0: effect in POST /api/settings, server.py:2229-2235 and engine.py:1696-1712.
"""

from dataclasses import dataclass

from ritmelli.kernel import Command, Role, command


@command(roles={Role.PC, Role.PHONE}, example=None)
@dataclass(frozen=True)
class VoiceEffect(Command):
    """id is the id of an effect in the effects of the voice slice,
    and none is no effect."""

    id: str
