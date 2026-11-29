"""Install the new version that was downloaded. Once the setup opens, the app closes by
itself, so the setup never stops it in the middle of a save. With the update task, the
task installs it when the app closes, and the app opens again. It refuses when the version is not downloaded yet, when
the setup changed after its check, or when Windows did not give the permission.
As in server.py:2414-2421 and atualizacao.py:486-521 of v0.7.0."""

from dataclasses import dataclass

from ritmelli.kernel import Command, Role, command


@command(roles={Role.PC}, example=None)
@dataclass(frozen=True)
class InstallNewVersion(Command): ...
