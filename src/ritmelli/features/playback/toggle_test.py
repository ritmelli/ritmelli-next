from ritmelli.audio.effects import PauseDeck, ResumeDeck, SilenceQuickSounds
from ritmelli.features.playback.ops.started import started
from ritmelli.features.playback.state import Anchor, PlaybackState, Track
from ritmelli.features.playback.toggle import Toggle
from ritmelli.kernel import Outcome, Rejected, State
from ritmelli.testing import run

ONE = Track("mock:one", "One")


def test_the_example_with_nothing_played_refuses_and_changes_nothing() -> None:
    example = Toggle(**(Toggle.EXAMPLE or {}))
    assert run(State(), example) == Outcome(
        State(), rejected=Rejected("playback.nothing_to_resume")
    )


def test_two_toggles_pause_the_playing_deck_and_then_play_it_on() -> None:
    pause = run(PlaybackState(ONE, "playing"), Toggle())
    assert pause == Outcome(
        State().put(PlaybackState(ONE, "paused")),
        effects=(PauseDeck(), SilenceQuickSounds()),
    )
    assert run(pause.state, Toggle()) == Outcome(
        State().put(PlaybackState(ONE, "playing")), effects=(ResumeDeck(),)
    )


def test_a_record_toggled_twice_while_it_loads_starts_playing_at_its_second() -> None:
    start = Anchor(0, 30.0)
    loading = State().put(PlaybackState(ONE, "loading", anchor=start, starting=True))
    pause = run(loading, Toggle())
    held = PlaybackState(ONE, "paused", anchor=start, starting=True)
    assert pause == Outcome(State().put(held), effects=(SilenceQuickSounds(),))
    resume = run(pause.state, Toggle())
    assert resume == Outcome(loading)
    state, _, effects = started(resume.state, 7, 30.0)
    playing = PlaybackState(ONE, "playing", anchor=Anchor(7, 30.0))
    assert (state[PlaybackState], effects) == (playing, ())
