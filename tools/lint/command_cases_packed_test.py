import ast
from pathlib import Path

import command_cases_packed as rule
import pytest

ROOT = Path(__file__).resolve().parents[2]
RUNNER = "from ritmelli.testing import run\n"
REFUSED = """\
def test_the_example_and_each_bad_target_or_duration_refuse_with_no_change() -> None:
    example = Enqueue(**json.loads(json.dumps(Enqueue.EXAMPLE)))
    refused = (
        (example, "not_on_shelf"),
        (Enqueue(), "nothing_to_queue"),
        (Enqueue(url="file:///x"), "bad_video"),
        (Enqueue(youtube_id="dQw4w9WgXcQ", duration=-1.0), "bad_duration"),
        (Enqueue(youtube_id="dQw4w9WgXcQ", duration=86400.5), "too_long"),
    )
    assert [run(State(), each) for each, _ in refused] == [
        Outcome(State(), rejected=Rejected(f"queue.{key}")) for _, key in refused
    ]
"""
IDLE_OR_ENDED = """\
def test_an_idle_or_ended_deck_plays_the_entry_now_and_it_leaves_both_orders() -> None:
    queue = QueueState((Q1, S2), shuffle=True, built_order=("q1", "q2"), next_qid=3)
    video = Enqueue(youtube_id="abcdefghijk", title="X", duration=200.0)
    track = Track("youtube:abcdefghijk", "X", 200.0)
    loading = PlaybackState(track, "loading", anchor=Anchor(0, 0.0), starting=True)
    left = replace(queue, next_qid=4, seed=6912158355717386040)
    assert run(queue, video) == Outcome(
        State().put(left).put(loading),
        effects=(Resolve("youtube:abcdefghijk", lane="deck.load"),),
        result=Queued("q3", 1, playing=True),
    )
    ended = State().put(queue).put(PlaybackState(ZERO, "ended"))
    after = State().put(replace(left, history=(ZERO,))).put(loading)
    assert run(ended, video).state == after
"""
STARTS = """\
def test_while_it_loads_it_goes_back_up_to_3_s_from_its_start_and_refuses_past() -> (
    None
):
    history = QueueState(history=(ONE,))
    two = PlaybackState(TWO, "loading", anchor=Anchor(0, 3.0), starting=True)
    queue = QueueState(items=(Entry("q0", "mock:two", "Two"),), next_qid=1)
    assert run(State().put(history).put(two), Previous()) == Outcome(
        State().put(queue).put(LOADING),
        effects=(RESOLVE,),
        result=WentBack("previous"),
    )
    held = replace(two, status="paused", anchor=Anchor(0, 30.0))
    for start in (State().put(history).put(held), State().put(two)):
        assert run(start, Previous()) == Outcome(
            start, rejected=Rejected("queue.loading")
        )
"""
PLAYING_OR_ENDED = """\
def test_a_record_on_the_deck_reads_its_second_or_with_no_history_starts_over() -> None:
    playing = State().put(QueueState(history=(ONE,))).put(PlaybackState(TWO, "playing"))
    assert run(playing, Previous()) == Outcome(
        playing, reply_on=ReadPosition("mock:two")
    )
    ended = State().put(PlaybackState(TWO, "ended"))
    assert run(ended, Previous()) == Outcome(
        State().put(PlaybackState(TWO, "playing")),
        effects=(SeekDeck(0.0),),
        result=WentBack("start"),
    )
"""
BOTH_VALUES = """\
def test_the_same_value_as_before_changes_nothing() -> None:
    on = QueueState(items=(Q2, Q1), shuffle=True, built_order=("q1", "q2"))
    off = QueueState(items=(Q2, Q1))
    assert [run(on, Shuffle(on=True)), run(off, Shuffle(on=False))] == [
        Outcome(State().put(on)),
        Outcome(State().put(off)),
    ]
"""
ONE_VALUE = """\
def test_the_same_value_as_before_changes_nothing() -> None:
    on = QueueState(items=(Q2, Q1), shuffle=True, built_order=("q1", "q2"))
    assert run(on, Shuffle(on=True)) == Outcome(State().put(on))
"""
TRIES = """\
def test_five_tries_with_no_code_to_match_count_no_miss() -> None:
    start = State().put(PairingState())
    state = start
    for _ in range(4):
        state = run(state, Pair("123456")).state
    assert run(state, Pair("123456")) == Outcome(
        start, rejected=Rejected("pairing.invalid")
    )
"""
SPANS = """\
def copies(texts: dict[str, list[str]]) -> abc.Iterator[str]:
    places: dict[str, list[tuple[str, int]]] = defaultdict(list)
    for path, n in [(p, n) for p in texts for n, t in enumerate(texts[p]) if t]:
        places[texts[path][n]].append((path, n))
    pairs = [(x, y) for s in places.values() for x in s for y in s if x[0] < y[0]]
    for (a, i), (b, j) in pairs:
        counted = [n for n in run(texts[a], texts[b], i, j) if texts[a][n]]
"""
ONE_MORE = """

def test_one_more_packed_case() -> None:
    for start in (ONE, TWO):
        assert run(start, Previous())
"""
CASES = {
    "#586": ("queue/enqueue_test.py", 24, REFUSED, 33, IDLE_OR_ENDED),
    "#623": ("queue/previous_test.py", 50, STARTS, 62, PLAYING_OR_ENDED),
    "#498": ("queue/shuffle_test.py", 40, BOTH_VALUES, 43, ONE_VALUE),
}
each = pytest.mark.parametrize(
    ("path", "start", "source", "line", "neighbor"), CASES.values(), ids=CASES
)


def hits(path: str, source: str) -> list[tuple[int, str]]:
    return rule.check(Path(path), ast.parse(source), source)


@each
def test_each_occurrence_fails_at_its_line_and_its_neighbor_of_today_passes(
    path: str,
    start: int,
    source: str,
    line: int,
    neighbor: str,
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    monkeypatch.setattr(rule, "HELD", {})
    above = RUNNER + "\n" * (start - 2)
    found = [
        hits(f"src/ritmelli/features/{path}", above + s) for s in (source, neighbor)
    ]
    assert found == [[(line, rule.MESSAGE)], []]


def test_a_loop_of_steps_a_parametrize_or_a_file_with_no_runner_passes(
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    monkeypatch.setattr(rule, "HELD", {})
    monitor = "src/ritmelli/features/mix/monitor_volume_test.py"
    assert [
        hits("src/ritmelli/features/pairing/pair_test.py", RUNNER + TRIES),
        hits(monitor, (ROOT / monitor).read_text("utf-8")),
        hits("tools/lint/line_copied_between_scripts.py", SPANS),
    ] == [[], [], []]


def test_the_features_pass_and_a_held_file_fails_with_one_more_packed_case() -> None:
    files = sorted((ROOT / "src/ritmelli/features").rglob("*.py"))
    sources = {p.relative_to(ROOT).as_posix(): p.read_text("utf-8") for p in files}
    assert [path for path, source in sources.items() if hits(path, source)] == []
    more = {path: len(hits(path, sources[path] + ONE_MORE)) for path in rule.HELD}
    assert more == {path: held + 1 for path, held in rule.HELD.items()}
