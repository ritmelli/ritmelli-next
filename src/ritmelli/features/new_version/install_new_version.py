"""Install the new version that was downloaded. Once the setup opens, the app closes,
so no save stops in the middle. With the update task, the task installs it when the app
closes, and the app opens again. It refuses when the version is not downloaded yet, the
setup changed after its check, or the setup did not open, as when Windows said no.
As `server.py:2414-2421` of `v0.7.0` and `atualizacao.py:486-521` of `v0.7.0`."""

from dataclasses import dataclass

from ritmelli.kernel import Command, Role, command


@command(roles={Role.PC}, example=None)
@dataclass(frozen=True)
class InstallNewVersion(Command): ...
