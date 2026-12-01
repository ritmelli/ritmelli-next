from dataclasses import replace

from ritmelli.audio.effects import QuickSoundEnded
from ritmelli.features.playback.state import PlaybackState
from ritmelli.kernel import Outcome, Result, State, on


@on(QuickSoundEnded)
def quick_sound_ended(state: State, event: QuickSoundEnded, /) -> Outcome[Result]:
    deck = state[PlaybackState]
    refs = [sound.ref for sound in deck.on_top]
    if event.of.tag not in refs:
        return Outcome(state)
    at = refs.index(event.of.tag)
    on_top = deck.on_top[:at] + deck.on_top[at + 1 :]
    return Outcome(state.put(replace(deck, on_top=on_top)))
