from ritmelli.audio.effects import ReadPosition, SilenceQuickSounds, StopDeck
from ritmelli.features.playback.state import PlaybackState, QuickSound, Track
from ritmelli.features.playback.stop import Stop
from ritmelli.features.queue.state import QueueState
from ritmelli.kernel import Outcome, State
from ritmelli.testing import run


def test_the_record_read_goes_to_the_history_and_the_quick_sound_stops() -> None:
    one, horn = Track("mock:one", "One"), QuickSound("shelf:r1", "Horn")
    deck = PlaybackState(one, "playing", on_top=(horn,))
    read = ReadPosition("save:mock:one")
    assert run(deck, Stop()) == Outcome(
        State().put(QueueState(history=(one,))).put(PlaybackState()),
        effects=(read, StopDeck(lane="deck.load"), SilenceQuickSounds()),
    )


def test_a_record_that_ended_goes_to_the_history_with_no_read() -> None:
    one = Track("mock:one", "One")
    assert run(PlaybackState(one, "ended"), Stop()) == Outcome(
        State().put(QueueState(history=(one,))).put(PlaybackState()),
        effects=(StopDeck(lane="deck.load"), SilenceQuickSounds()),
    )
