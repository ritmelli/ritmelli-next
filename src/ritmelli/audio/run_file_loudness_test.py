import pytest

from ritmelli.audio import run
from ritmelli.audio.effects import (
    AdoptDeck,
    ArmTransition,
    DeckHandedOver,
    DeckStarted,
    DropTransition,
    GainAimed,
    LoadDeck,
    LoudnessMeasured,
    PrepareTransition,
    StopDeck,
)
from ritmelli.audio.feeder import Feed
from ritmelli.audio.messages import DeckGain, HandedOver, Started
from ritmelli.audio.run_test import attached
from ritmelli.audio.run_test import detached as detached
from ritmelli.audio.transition.planner import VOLUME, Planned

A = LoadDeck("a.wav", 0.0, False, None)
C = LoadDeck("c.wav", 0.0, False, None)
MEASURED = LoadDeck("b.wav", 0.0, False, -12.0)


def test_the_measure_of_the_record_on_the_deck_aims_it_and_its_next_plan() -> None:
    sound, posted = attached()
    run.load_deck(A, posted.append)
    run.on_event(Started(1, 0, 0.0))
    sound.calls.clear()
    sound.asked[0][1](-14.0)
    run.prepare_transition(PrepareTransition(MEASURED), posted.append)
    planned = (Feed(2, "b.wav", 0.0, False, False), (-14.0, -12.0))
    measured = [LoudnessMeasured(A, -14.0), GainAimed(A, 3.0)]
    assert [stream for stream, _ in sound.asked] == ["a.wav"]
    assert sound.calls == [DeckGain(0, 3.0), planned]
    assert posted == [DeckStarted(A, 0, 0.0), *measured]


def test_a_file_with_no_loudness_is_measured_once_at_a_time_and_aims_itself() -> None:
    sound, posted = attached()
    run.load_deck(MEASURED, posted.append)
    run.load_deck(LoadDeck("https://a", 0.0, False, None), posted.append)
    run.load_deck(A, posted.append)
    run.load_deck(A, posted.append)
    run.load_deck(C, posted.append)
    sound.asked[0][1](-14.0)
    sound.asked[1][1](None)
    run.load_deck(C, posted.append)
    run.stop_deck(StopDeck(), posted.append)
    sound.asked[2][1](-20.0)
    asked = [stream for stream, _ in sound.asked]
    assert (asked, posted) == (["a.wav", "c.wav", "c.wav"], [])


@pytest.mark.parametrize("after", [False, True])
def test_the_next_record_measured_at_its_prepare_is_aimed_once_on_air(
    after: bool,
) -> None:
    sound, posted = attached()
    run.load_deck(MEASURED, posted.append)
    run.prepare_transition(PrepareTransition(C), posted.append)
    if not after:
        sound.asked[0][1](-14.0)
    sound.dones[0](Planned(900, 850, 700, 7.0, -3.0, VOLUME))
    run.arm_transition(arm := ArmTransition("q1"), posted.append)
    sound.calls.clear()
    posted.clear()
    run.on_event(HandedOver(token=2, frame=48000, seconds=7.0, out_seconds=58.5))
    run.adopt_deck(adopt := AdoptDeck(), posted.append)
    if after:
        sound.asked[0][1](-14.0)
    measured = [LoudnessMeasured(adopt, -14.0), GainAimed(adopt, 3.0)]
    on_air = [DeckHandedOver(arm, 48000, 7.0, 58.5), GainAimed(C, -3.0), *measured]
    assert (sound.asked[0][0], sound.calls) == ("c.wav", ["halt", DeckGain(1, 3.0)])
    assert posted == on_air


@pytest.mark.parametrize("lufs", [-14.0, None])
def test_the_plan_waits_for_the_measure_of_the_record_on_air_unless_dropped(
    lufs: float | None,
) -> None:
    sound, posted = attached()
    run.load_deck(A, posted.append)
    run.prepare_transition(PrepareTransition(C), posted.append)
    run.drop_transition(DropTransition(), posted.append)
    sound.asked[0][1](-14.0)
    run.load_deck(A, posted.append)
    run.prepare_transition(PrepareTransition(C), posted.append)
    sound.asked[1][1](-20.0)
    sound.asked[2][1](lufs)
    planned = (Feed(3, "c.wav", 0.0, False, False), (lufs, None))
    assert (len(sound.dones), sound.calls[-1]) == (1, planned)
