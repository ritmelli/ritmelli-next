from dataclasses import dataclass

from ritmelli.kernel import slice_


@slice_
@dataclass(frozen=True)
class TelemetryState:
    choice: str | None = None
    text_version: str | None = None
