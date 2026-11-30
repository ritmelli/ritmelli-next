"""Play a short beep in the microphone, in what the game hears, to test the path. With the
voice muted it refuses, and no beep plays when the voice comes back.
As the POST /api/sinal of v0.7.0, server.py:2267-2271."""

from dataclasses import dataclass

from ritmelli.kernel import Command, Role, command


@command(roles={Role.PC, Role.REMOTE}, example=None)
@dataclass(frozen=True)
class PlayTestTone(Command): ...
