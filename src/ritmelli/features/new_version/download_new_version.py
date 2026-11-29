"""Download the new version that was found. With the update task, the task runs a round
now and downloads it. With nothing new to download, it refuses.
As in server.py:2408-2412 and atualizacao.py:393-408 of v0.7.0."""

from dataclasses import dataclass

from ritmelli.kernel import Command, Role, command


@command(roles={Role.PC}, example=None)
@dataclass(frozen=True)
class DownloadNewVersion(Command): ...
