"""Turn the usage data and the error reports on or off. The choice made in the app wins
over the one made in the setup, and turning them off drops what was not sent yet. A
build that never sends them refuses.
As in server.py:2388-2396 and metricas.py:404-421 of v0.7.0."""

from dataclasses import dataclass

from ritmelli.kernel import Command, Role, command


@command(roles={Role.PC}, example=None)
@dataclass(frozen=True)
class Telemetry(Command):
    """on is true to send them, false to stop."""

    on: bool
