"""Rename a record of the shelf, or put it in the quick sounds by hand or take it out.
The deck shows the new title at once when it plays that record. A title that cannot be
saved refuses. As the PATCH /api/library/{iid} of v0.7.0, server.py:2078-2088."""

from dataclasses import dataclass

from ritmelli.kernel import Command, Role, command


@command(roles={Role.PC, Role.PHONE}, example=None)
@dataclass(frozen=True)
class Edit(Command):
    """id is the record.
    title is its new name; a blank one keeps the name it has.
    quick puts the record in the quick sounds, or takes it out. A record up to 15 s is
    there anyway."""

    id: str
    title: str | None = None
    quick: bool | None = None
