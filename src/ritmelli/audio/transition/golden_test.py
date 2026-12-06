from collections.abc import Callable, Mapping
from pathlib import Path
from typing import Any

import numpy as np
from numpy.testing import assert_allclose
from numpy.typing import NDArray

from ritmelli.audio.messages import RATE
from ritmelli.audio.transition.beats import bass_swap, last_beat, on_grid, ratio
from ritmelli.audio.transition.choice import Choice, choice
from ritmelli.audio.transition.ending import BlockLevels, Ending, beginning, ending
from ritmelli.audio.transition.entry import body, dj_entry, level, low_intro
from ritmelli.audio.transition.handover import handover

GOLDEN = Path(__file__).with_name("golden.npz")
LAST_BITS_OF_A_LEVEL = 8 * np.spacing(21.0)
PORTED = (
    "ending beginning choice handover ratio low_intro dj_entry level body last_beat"
    " on_grid bass_swap velocity_out ramp_out phase_excerpt_start"
).split()
PENDING: list[str] = []
LEFT_OUT: list[str] = []


def given(golden: Any, value: NDArray[Any]) -> object:
    if value.ndim:
        return value
    if isinstance(item := value.item(), str):
        return golden[item]
    return item


def replayed(functions: Mapping[str, Callable[..., object]]) -> dict[str, int]:
    count = dict.fromkeys(functions, 0)
    with np.load(GOLDEN) as golden:
        for name, function in functions.items():
            case = 0
            while (prefix := f"{name}/{case}/") + "returned" in golden.files:
                case += 1
                called: list[object] = []
                while (slot := f"{prefix}{len(called)}") in golden.files:
                    called.append(given(golden, golden[slot]))
                if (sr := f"{prefix}sr") in golden.files:
                    called.append(golden[sr].item())
                returned = np.array(function(*called), dtype=np.float64)
                expected = golden[f"{prefix}returned"]
                assert_allclose(
                    returned,
                    expected,
                    rtol=0,
                    atol=LAST_BITS_OF_A_LEVEL,
                    err_msg=prefix,
                )
                count[name] += 1
    return count


def chosen(end: float, drop: float, low: float, _: float) -> Choice:
    return choice(Ending(end, drop, low))


def level_of_another_cpu(levels: BlockLevels, start: float, end: float) -> float:
    return level(levels, start, end) + np.spacing(21.0)


def swapped(
    beat: float, period: float, swap: float, start: float, pad: int, sr: float = RATE
) -> tuple[float, int, int]:
    return bass_swap(beat, period, swap, start, pad, sr)


def test_ending_and_beginning_give_what_v0_7_0_gave() -> None:
    counted = replayed({"ending": ending, "beginning": beginning})
    assert counted == {"ending": 8, "beginning": 8}


def test_choice_gives_what_v0_7_0_gave() -> None:
    assert replayed({"choice": chosen}) == {"choice": 8}


def test_handover_gives_what_v0_7_0_gave() -> None:
    assert replayed({"handover": handover}) == {"handover": 4}


def test_the_entry_of_the_next_track_gives_what_v0_7_0_gave() -> None:
    counted = replayed(
        {"level": level, "body": body, "low_intro": low_intro, "dj_entry": dj_entry}
    )
    assert counted == {"level": 7, "body": 2, "low_intro": 1, "dj_entry": 6}
    replayed({"level": level_of_another_cpu})


def test_ratio_and_the_beats_give_what_v0_7_0_gave() -> None:
    counted = replayed(
        {
            "ratio": ratio,
            "last_beat": last_beat,
            "on_grid": on_grid,
            "bass_swap": swapped,
        }
    )
    assert counted == {"ratio": 8, "last_beat": 1, "on_grid": 6, "bass_swap": 6}


def test_the_golden_file_holds_each_function_of_the_transition_math() -> None:
    with np.load(GOLDEN) as golden:
        cases = [key for key in golden.files if key.endswith("/returned")]
    assert len(cases) == 75
    assert {case.split("/")[0] for case in cases} == {*PORTED, *PENDING, *LEFT_OUT}
