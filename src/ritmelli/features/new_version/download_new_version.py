"""Download the new version that was found. With the update task, the task runs a round
now and downloads it, and this refuses only when the task is missing or did not run.
Without the task, this refuses unless a new version was found and the status is idle.
As `server.py:2408-2412` of `v0.7.0` and `atualizacao.py:393-408` of `v0.7.0`."""

from dataclasses import dataclass

from ritmelli.kernel import Command, Role, command


@command(roles={Role.PC}, example=None)
@dataclass(frozen=True)
class DownloadNewVersion(Command): ...
