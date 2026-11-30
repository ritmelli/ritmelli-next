"""Monitor one's own voice: it plays in the headphones with its effect, also when the voice
is muted. Without headphones nothing plays. Not saved: the app starts with it off.
In v0.7.0: voice_monitor in POST /api/settings, server.py:2226-2228 and engine.py:1908-1911.
"""

from dataclasses import dataclass

from ritmelli.kernel import Command, Role, command


@command(roles={Role.PC, Role.PHONE}, example=None)
@dataclass(frozen=True)
class VoiceMonitor(Command):
    """on is true to hear one's own voice in the headphones, and false to stop."""

    on: bool
