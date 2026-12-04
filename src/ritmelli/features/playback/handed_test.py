from ritmelli.audio.effects import AdoptDeck, RepeatDeck
from ritmelli.features.library.state import DeckHeard
from ritmelli.features.playback.ops.handed import handed
from ritmelli.features.playback.ops.started import NowPlaying
from ritmelli.features.playback.state import Anchor, PlaybackState, Track
from ritmelli.features.queue.state import QueueState
from ritmelli.kernel import Message, Outcome, State

ONE = Track("mock:one", "One", 240.0)
TWO = Track("mock:two", "Two", 200.0)
ADOPTED = AdoptDeck(lane="deck.load")
HEARD = DeckHeard("mock:two", 0.5, True)
NOW = NowPlaying("mock:two", "Two")
ON_AIR = PlaybackState(TWO, "playing", anchor=Anchor(9, 0.5))


def test_the_next_track_plays_with_no_load_and_no_error_and_is_heard() -> None:
    refused = Message("queue.play_failed", {}, "Could not play Three.")
    paused = PlaybackState(ONE, "paused", error=refused, anchor=Anchor(3, 235.0))
    retrying = QueueState(retrying="mock:three", retries=2)
    state = State().put(paused).put(retrying)
    assert handed(state, TWO, 9, 0.5) == Outcome(
        State().put(ON_AIR).put(QueueState()),
        effects=(ADOPTED,),
        events=(HEARD,),
        result=NOW,
    )


def test_repeat_of_the_track_going_out_is_turned_off_for_the_next() -> None:
    repeating = State().put(PlaybackState(ONE, "playing", repeat=True))
    assert handed(repeating, TWO, 9, 0.5) == Outcome(
        State().put(ON_AIR),
        effects=(RepeatDeck(False), ADOPTED),
        events=(HEARD,),
        result=NOW,
    )
