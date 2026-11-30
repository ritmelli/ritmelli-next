"""Mute: the voice stops going to the game, and the music goes on. One's own voice still
plays in the headphones, to try an effect away from the game. Not saved: the app starts
with the voice on.
In v0.7.0: mic_mute in POST /api/settings, server.py:2226-2228 and engine.py:1904-1908.
"""

from dataclasses import dataclass

from ritmelli.kernel import Command, Role, command


@command(roles={Role.PC, Role.PHONE}, example=None)
@dataclass(frozen=True)
class Mute(Command):
    """on is true to mute the voice, and false to send it to the game again."""

    on: bool
