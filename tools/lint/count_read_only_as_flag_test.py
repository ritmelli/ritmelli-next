import ast
from pathlib import Path

import count_read_only_as_flag as rule
import pytest

TONES = "nothing reads tones. Drop it, or read what it holds."
OCCURRENCES = {
    "#100": (
        35,
        "changed is read only as yes or no. Keep a bool.",
        "\n" * 30
        + """\
def _put_on_all() -> mic_check.Report | None:
    app = Path(sys.executable).parent
    dll = app / "_internal" / "microfone" / "micfx.dll"
    replaced = filter_dll.place(str(dll), str(app / "microfone"))
    changed = 0
    for endpoint, name, device in mic_slots.microphones():
        with contextlib.suppress(mic_slots.LeftOut):
            if mic_slots.put_on(endpoint):
                changed += 1
    if changed or replaced:
        filter_dll.restart(only_service=not changed)
    return mic_check.after_restart() if changed or replaced else None
""",
    ),
    "#740": (
        183,
        "found is read only as yes or no. Keep a bool.",
        "\n" * 178
        + """\
def main(root: Path, base: str) -> int:
    listed = (root / "tools" / "mutation" / "equivalent.toml").read_text("utf-8")
    mutants = tomllib.loads(listed).get("mutant", [])
    equivalent = {(m["file"], m["function"], m["change"]) for m in mutants}
    found: list[str] = []
    for path, numbers in changed(root, base).items():
        with tempfile.TemporaryDirectory(ignore_cleanup_errors=True) as folder:
            found += survivors(copied(root, Path(folder)), path, numbers, equivalent)
    return 1 if found else 0
""",
    ),
    "#631": (
        111,
        TONES,
        "\n" * 107
        + """\
@pytest.fixture
def replay(tmp_path: Path, monkeypatch: pytest.MonkeyPatch) -> Replay:
    def replayed(script: str) -> str:
        tones: list[object] = []

        def check_call(command: list[object]) -> None:
            tones.append(command)

        monkeypatch.setattr(subprocess, "check_call", check_call)
        return script

    return replayed
""",
    ),
    "#734": (
        111,
        TONES,
        "\n" * 101
        + """\
@pytest.fixture
def replay(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch, capsys: pytest.CaptureFixture[str]
) -> Replay:
    @contextmanager
    def apps(*_: object) -> Generator[dict[str, str]]:
        yield {"old": "old", "new": "new"}

    def replayed(script: str) -> str:
        tones: list[object] = []

        def tone(command: list[object], timeout: float) -> None:
            tones.append(command)

        monkeypatch.setattr(subprocess, "check_call", tone)
        return capsys.readouterr().out

    return replayed
""",
    ),
}
EVERY_TEST_AND_GROWTH = """\
async def every(items: list[int]) -> bool:
    tried = 0
    while tried:
        tried += 1
    sizes = list()
    sizes.extend(items)
    assert sizes
    seen = set()
    seen.add(items)
    return bool(seen)
"""
LEFT_ALONE = """\
SHOWN = []
SHOWN.append(1)
assert SHOWN


def _remove() -> None:
    changed = False
    for endpoint, _, _ in mic_slots.microphones():
        changed |= mic_slots.give_back(endpoint)
    error = filter_dll.restart(only_service=False) if changed else None


def survivors(root: Path, path: str) -> list[str]:
    found: list[str] = []
    for function, parent, field, node in sites(ast.parse(source), "<module>"):
        found.append(shown(f"{path}:{node.lineno}: {function}"))
    return found


def asker(side: str) -> tuple[Asked, Callable[..., Reply]]:
    asked: Asked = []

    def ask(*call: object) -> Reply:
        asked.append(call)

    return asked, ask


def test_a_record_saved_away_stays_away(tmp_path: Path) -> None:
    events: list[Event] = []
    run.save_shelf(SaveShelf((kept,)), events.append)


def leave(self, items: list[int]) -> object:
    self.calls = []
    count: int
    kept = shown = []
    kept.append(items)
    first = [items]
    first.append(items)
    waiting = []
    total = 0
    total += 1
    left = 0
    left -= 1
    queue = []
    queue.append(items)
    sizes = []
    sizes.append(items)
    assert first and waiting and left
    return shown, -total, queue.pop(), len(sizes)
"""


def flagged(source: str) -> list[tuple[int, str]]:
    return rule.check(Path("src/planted.py"), ast.parse(source), source)


@pytest.mark.parametrize("pr", OCCURRENCES)
def test_it_flags_each_occurrence_on_its_line(pr: str) -> None:
    line, message, source = OCCURRENCES[pr]
    assert flagged(source) == [(line, message)]


def test_each_test_and_each_way_to_grow_is_seen() -> None:
    assert flagged(EVERY_TEST_AND_GROWTH) == [
        (2, "tried is read only as yes or no. Keep a bool."),
        (5, "sizes is read only as yes or no. Keep a bool."),
        (8, "seen is read only as yes or no. Keep a bool."),
    ]


def test_a_bool_a_read_list_a_passed_append_and_module_code_pass() -> None:
    assert flagged(LEFT_ALONE) == []
