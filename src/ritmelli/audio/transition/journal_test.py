from dataclasses import asdict, replace
from datetime import UTC, datetime
from pathlib import Path

import pytest

from ritmelli.audio.core.deck_test import block
from ritmelli.audio.transition.journal import line, portrait, write
from ritmelli.audio.transition.planner import VOLUME, Planned
from ritmelli.audio.transition.planner_test import kept, track, volume

NOON = datetime(2025, 6, 15, 12, tzinfo=UTC).timestamp()
DAY = 24 * 3600.0


def test_a_line_holds_the_plan_the_end_and_portrait_of_a_and_the_margin_left() -> None:
    out = kept(60.0, 50, track((45, 0.25), (5, 0.0)))
    plan, refused = volume(60.75, 0.0, 0.25), replace(VOLUME, reason="short_start")
    said = line(out, Planned(75, 45, 25, 0.25, 0.0, plan), 0.125, 60.5)
    ended = {"end": 61.0, "portrait": [-12.0, -12.0, -12.0, -12.0, -15.1]}
    assert said == {"plan": asdict(plan), **ended, "took": 0.125, "ahead": 0.25}
    assert line(out, refused, 0.5, 60.5) == {
        "plan": asdict(refused),
        **ended,
        "took": 0.5,
        "ahead": None,
    }


def test_the_portrait_is_the_level_of_each_tenth_back_from_the_end_of_a() -> None:
    blocks = [block(1.0), *track((10, 0.1), (9, 0.0), (1, 0.5), (10, 0.0))]
    assert portrait(kept(0.0, 0, blocks)) == [0.0, -20.0, -16.0, -120.0]


def test_each_line_goes_to_the_file_of_its_day_with_its_time(tmp_path: Path) -> None:
    folder = tmp_path / "logs" / "passagens"
    write(folder, NOON, {"plan": 1})
    write(folder, NOON + 60, {"plan": 2})
    write(folder, NOON + DAY, {"plan": 3})
    days = {day.name: day.read_text("utf-8") for day in folder.iterdir()}
    assert days == {
        "2025-06-15.jsonl": '{"time": 1749988800.0, "plan": 1}\n'
        '{"time": 1749988860.0, "plan": 2}\n',
        "2025-06-16.jsonl": '{"time": 1750075200.0, "plan": 3}\n',
    }


def test_a_file_more_than_seven_days_old_goes_at_the_next_line(tmp_path: Path) -> None:
    for name in ("2025-06-07.jsonl", "2025-06-08.jsonl"):
        (tmp_path / name).write_text("{}\n", "utf-8")
    write(tmp_path, NOON, {})
    assert sorted(day.name for day in tmp_path.iterdir()) == [
        "2025-06-08.jsonl",
        "2025-06-15.jsonl",
    ]


def test_a_folder_that_cannot_be_written_says_why_and_raises_nothing(
    tmp_path: Path, capsys: pytest.CaptureFixture[str]
) -> None:
    taken = tmp_path / "passagens-ç"
    taken.write_text("", "utf-8")
    write(taken, NOON, {})
    said = capsys.readouterr().err
    assert said.startswith("the journal of transitions failed: ")
    assert said.count("\n") == 1 and said.endswith("passagens-\\xe7'\"\n")
