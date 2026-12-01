"""Waveform: the low, mid and high bands of a track, for the DJ visor of the pc. A record
of the shelf is drawn from its file, and any other track from what the deck has read of
its stream. A newer request drops the one before. The reply holds the columns in base64,
and a track with no waveform is refused. As `server.py:1978-1984` of v0.7.0."""

from dataclasses import dataclass

from ritmelli.kernel import Command, Role, command


@command(roles={Role.PC}, example=None)
@dataclass(frozen=True)
class Waveform(Command):
    """ref names the track as the deck and the queue name it: shelf:<id> for a record of
    the shelf, or the ref of a source."""

    ref: str
