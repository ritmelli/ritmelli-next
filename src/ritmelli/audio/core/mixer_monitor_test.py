import numpy as np

from ritmelli.audio.core.mixer_test import Parts
from ritmelli.audio.messages import BLOCK, Load, MonitorMusic, MonitorVoice


def test_the_music_reaches_the_headphones_at_its_level_with_the_game_at_0() -> None:
    parts = Parts(Load(1, 0, 1, 0.0))
    parts.mixer.render()
    loud = np.tile(np.array([4.0, -4.0], np.float32), (BLOCK, 1))
    assert parts.deck.put(1, loud) and parts.deck.put(1, loud)
    parts.inbox.append(MonitorMusic(True, 0.5))
    parts.mixer.render()
    game, headphones = parts.mixer.render()
    assert headphones is not None
    assert (headphones == [1.0, -1.0]).all()
    assert not game.any()
    assert parts.levels.now["track"] == 2.0
    parts.inbox.append(MonitorMusic(False, 0.5))
    assert parts.mixer.render().headphones is None


def test_one_s_own_voice_reaches_the_headphones_at_its_level() -> None:
    parts = Parts(MonitorVoice(True, 0.5))
    parts.mixer.voice(np.full(BLOCK, 0.5, np.float32), False)
    headphones = parts.mixer.render().headphones
    assert headphones is not None
    assert (headphones == 0.25).all()
    assert parts.levels.now["mic"] == 0.5
    parts.inbox.append(MonitorVoice(False, 0.5))
    assert parts.mixer.render().headphones is None


def test_one_s_own_voice_reaches_the_game_only_when_the_lap_asks() -> None:
    parts = Parts()
    voice = np.full(BLOCK, 0.5, np.float32)
    parts.mixer.voice(voice, True)
    asked = parts.mixer.render().game.copy()
    parts.mixer.voice(voice, False)
    assert (asked == 0.5).all()
    assert not parts.mixer.render().game.any()
