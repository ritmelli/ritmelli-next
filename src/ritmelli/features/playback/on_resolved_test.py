from ritmelli.audio.effects import PlayQuickSound
from ritmelli.features.library.state import LibraryState, Record
from ritmelli.features.playback.on_resolved import resolved
from ritmelli.features.playback.state import PlaybackState, QuickSound
from ritmelli.kernel import Outcome, State
from ritmelli.sources.effects import Resolve, Resolved

R2 = Record("r2", "Horn", 5.0, None, None, None, "")
R3 = Record("r3", "Siren", 200.0, None, None, None, "", quick=True)


def found(ref: str, /) -> Resolved:
    return Resolved(Resolve(ref), f"memory:{ref}")


def test_a_record_in_the_quick_sounds_by_hand_plays_on_top_up_to_120_s() -> None:
    start = State().put(LibraryState(shelf=(R2, R3)))
    on_top = PlaybackState(on_top=(QuickSound("shelf:r3", "Siren"),))
    sound = PlayQuickSound("memory:shelf:r3", 120.0, "shelf:r3")
    assert resolved(start, found("shelf:r3")) == Outcome(
        start.put(on_top), effects=(sound,)
    )


def test_any_other_record_plays_on_top_up_to_15_s() -> None:
    start = State().put(LibraryState(shelf=(R2,)))
    on_top = PlaybackState(on_top=(QuickSound("shelf:r2", "Horn"),))
    sound = PlayQuickSound("memory:shelf:r2", 15.0, "shelf:r2")
    assert resolved(start, found("shelf:r2")) == Outcome(
        start.put(on_top), effects=(sound,)
    )


def test_the_ninth_quick_sound_takes_the_oldest_off_the_top() -> None:
    eight = tuple(QuickSound(f"shelf:o{n}", f"O{n}") for n in range(1, 9))
    start = State().put(LibraryState(shelf=(R2,))).put(PlaybackState(on_top=eight))
    on_top = PlaybackState(on_top=(*eight[1:], QuickSound("shelf:r2", "Horn")))
    sound = PlayQuickSound("memory:shelf:r2", 15.0, "shelf:r2")
    assert resolved(start, found("shelf:r2")) == Outcome(
        start.put(on_top), effects=(sound,)
    )
