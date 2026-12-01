from ritmelli.audio.effects import SilenceQuickSounds, StopDeck
from ritmelli.features.playback.ops.stopped import stopped
from ritmelli.features.playback.state import Anchor, PlaybackState, QuickSound, Track
from ritmelli.kernel import Message, State


def test_stopped_empties_every_field_of_the_deck_and_silences_quick_sounds() -> None:
    full = PlaybackState(
        track=Track("mock:one", "One", 200.0, "Channel", "thumb"),
        status="playing",
        error=Message("queue.play_failed", {"title": "Two"}, "Could not play Two."),
        repeat=True,
        anchor=Anchor(7, 30.0),
        on_top=(QuickSound("shelf:r1", "Horn"),),
        gain_db=-3.0,
        starting=True,
    )
    assert stopped(State().put(full)) == (
        State().put(PlaybackState()),
        (StopDeck(lane="deck.load"), SilenceQuickSounds()),
    )
