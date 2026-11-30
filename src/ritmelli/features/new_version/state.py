from dataclasses import dataclass

from ritmelli.kernel import Message, slice_


@slice_
@dataclass(frozen=True)
class NewVersionState:
    version: str | None = None
    notes: str | None = None
    size: int | None = None
    status: str = "idle"
    progress: float | None = None
    error: Message | None = None
    automatic: bool = False
