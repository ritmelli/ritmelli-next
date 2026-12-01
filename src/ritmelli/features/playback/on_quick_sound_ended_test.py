from ritmelli.audio.effects import PlayQuickSound, QuickSoundEnded
from ritmelli.features.playback.on_quick_sound_ended import quick_sound_ended
from ritmelli.features.playback.state import PlaybackState, QuickSound
from ritmelli.kernel import Outcome, State

HORN = QuickSound("shelf:r2", "Horn")
SIREN = QuickSound("shelf:r3", "Siren")
ENDED = QuickSoundEnded(PlayQuickSound("memory:shelf:r2", 15.0, "shelf:r2"))


def test_the_end_takes_off_only_the_first_sound_of_its_record() -> None:
    start = State().put(PlaybackState(on_top=(HORN, SIREN, HORN)))
    after = State().put(PlaybackState(on_top=(SIREN, HORN)))
    assert quick_sound_ended(start, ENDED) == Outcome(after)


def test_the_end_of_a_sound_no_longer_on_top_changes_nothing() -> None:
    start = State().put(PlaybackState(on_top=(SIREN,)))
    assert quick_sound_ended(start, ENDED) == Outcome(start)
