"""Choose the voice of the voice changer pedal. The choice is saved, and choosing the voice
that is already chosen measures the pitch of the one who speaks again. With no pedal it
refuses, and a pedal that does not answer in 15 s fails.
See the POST /api/pedal_voz in `server.py:2291-2307` of `v0.7.0` and
`pistavoz.py:167-181` of `v0.7.0`.
"""

from dataclasses import dataclass

from ritmelli.kernel import Command, Role, command


@command(roles={Role.PC, Role.PHONE}, example=None)
@dataclass(frozen=True)
class PedalVoice(Command):
    """voice is the id of one of the voices of the pedal."""

    voice: str
