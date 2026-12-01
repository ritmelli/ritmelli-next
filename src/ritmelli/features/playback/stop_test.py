from ritmelli.audio.effects import SilenceQuickSounds, StopDeck
from ritmelli.features.playback.state import PlaybackState, QuickSound, Track
from ritmelli.features.playback.stop import Stop
from ritmelli.features.queue.state import QueueState
from ritmelli.kernel import Outcome, State
from ritmelli.testing import run


def test_the_record_goes_to_the_history_and_the_quick_sound_goes_silent() -> None:
    zero, one = Track("mock:zero", "Zero"), Track("mock:one", "One")
    horn = QuickSound("shelf:r1", "Horn")
    deck = PlaybackState(track=one, status="playing", repeat=True, on_top=(horn,))
    start = State().put(QueueState(history=(zero,))).put(deck)
    assert run(start, Stop()) == Outcome(
        State().put(QueueState(history=(zero, one))).put(PlaybackState()),
        effects=(StopDeck(lane="deck.load"), SilenceQuickSounds()),
    )
