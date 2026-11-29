from ritmelli.audio.effects import SetMusicGain
from ritmelli.kernel import Emit, runs

gains: dict[str, float] = {}


@runs(SetMusicGain, rail="sound")
def set_music_gain(effect: SetMusicGain, _emit: Emit, /) -> None:
    gains["music"] = effect.level
