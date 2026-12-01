"""Delete a record from the shelf, and its file. The deck keeps playing it, and the file
goes when the deck lets go of it, unless the record is saved again first. The record
leaves the queue and the history too.
As the DELETE /api/library/{iid} in `server.py:2090-2099` of `v0.7.0`."""

from dataclasses import dataclass

from ritmelli.kernel import Command, Role, command


@command(roles={Role.PC, Role.PHONE}, example=None)
@dataclass(frozen=True)
class Delete(Command):
    """id is the record."""

    id: str
