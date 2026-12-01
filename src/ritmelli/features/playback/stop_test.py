from ritmelli.audio.effects import SilenceQuickSounds, StopDeck
from ritmelli.features.library.state import LibraryState, Record
from ritmelli.features.playback.play import Play
from ritmelli.features.playback.state import PlaybackState, QuickSound, Track
from ritmelli.features.playback.stop import Stop
from ritmelli.features.queue.state import QueueState
from ritmelli.kernel import Outcome, State
from ritmelli.testing import run


def test_the_record_goes_to_the_history_and_the_quick_sound_goes_silent() -> None:
    one, horn = Track("mock:one", "One"), QuickSound("shelf:r1", "Horn")
    deck = PlaybackState(track=one, on_top=(horn,))
    assert run(deck, Stop()) == Outcome(
        State().put(QueueState(history=(one,))).put(PlaybackState()),
        effects=(StopDeck(lane="deck.load"), SilenceQuickSounds(lane="quick.find")),
    )


def test_the_stop_takes_the_lane_of_a_quick_sound_asked_before_it() -> None:
    horn = Record("r2", "Horn", 5.0, None, None, None, "")
    asked = run(LibraryState(shelf=(horn,)), Play("r2"))
    (find,) = asked.effects
    lanes = {effect.lane for effect in run(asked.state, Stop()).effects}
    assert find.lane in lanes - {None}
