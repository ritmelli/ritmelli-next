from ritmelli.kernel import Emit, runs
from ritmelli.storage.effects import SaveSettings

saved: dict[str, float] = {}


@runs(SaveSettings, rail="storage")
def save_settings(effect: SaveSettings, _emit: Emit, /) -> None:
    saved[effect.name] = effect.value
