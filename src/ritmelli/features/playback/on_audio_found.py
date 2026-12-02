from dataclasses import replace

from ritmelli.audio.effects import PlayQuickSound
from ritmelli.features.library.state import LibraryState
from ritmelli.features.playback.ops.draw_waveform import draw_waveform
from ritmelli.features.playback.play import QUICK
from ritmelli.features.playback.state import PlaybackState, QuickSound
from ritmelli.kernel import Constant, Outcome, Result, State, on
from ritmelli.storage.effects import AudioFound

QUICK_MOST = Constant(
    120.0,
    "s",
    why="A record put in the quick sounds by hand plays on top up to this long, as in"
    " v0.7.0.",
)
MOST = Constant(
    8,
    "sounds",
    why="As many quick sounds as the sound plays at once: a ninth stops the oldest.",
)


@on(AudioFound)
def audio_found(state: State, event: AudioFound, /) -> Outcome[Result]:
    if event.of.lane == "playback.waveform":
        return draw_waveform(state, event.stream)
    shelf = state[LibraryState].shelf
    record = next(each for each in shelf if each.id == event.of.record)
    ref = f"shelf:{record.id}"
    seconds = QUICK_MOST if record.quick else QUICK
    deck = state[PlaybackState]
    on_top = (*deck.on_top, QuickSound(ref, record.title))[-int(MOST) :]
    sound = PlayQuickSound(event.stream, seconds, ref)
    return Outcome(state.put(replace(deck, on_top=on_top)), effects=(sound,))
