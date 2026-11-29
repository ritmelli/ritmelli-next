from pathlib import Path

import line_copied_between_scripts as rule
import pytest
from line_copied_between_scripts_test import plant

KERNEL = "src/ritmelli/kernel"
QUEUE = "src/ritmelli/features/queue"
REFUSE = [
    "def refuse(effect: Resolve, _emit: Emit, /) -> None:",
    "    raise RuntimeError(effect.ref)",
]
BOUND_REPLY = [
    "def test_an_executor_that_raises_ends_the_reply_bound_to_its_effect(",
    "    request: pytest.FixtureRequest,",
    ") -> None:",
    *(f"    {line}" for line in REFUSE),
]
FAILED = [
    "    track = cast(Track, state[PlaybackState].track)",
    '    refused = Rejected("queue.play_failed", title=track.title, reason=event.reason)',
    "    said = message(__name__, refused.key, **refused.params)",
    "    return Outcome(failed(state, said), rejected=refused)",
]
WALK = [
    "    if kind in walked:",
    "        return False",
    "    inner = get_type_hints(kind).values() if is_dataclass(kind) else get_args(kind)",
]
HOLDS = "def holds_a_path(kind: object, walked: frozenset[object], /) -> bool:"
OCCURRENCES = {
    "#282": (
        {
            f"{KERNEL}/keeper_test.py": (57, REFUSE),
            f"{KERNEL}/reply_test.py": (104, BOUND_REPLY),
        },
        (f"{KERNEL}/keeper_test.py:57-58", f"{KERNEL}/reply_test.py:107-108"),
    ),
    "#284": (
        {
            f"{QUEUE}/on_deck_failed.py": (12, FAILED),
            f"{QUEUE}/on_resolve_failed.py": (12, FAILED),
        },
        (f"{QUEUE}/on_deck_failed.py:12-15", f"{QUEUE}/on_resolve_failed.py:12-15"),
    ),
    "#296": (
        {
            "src/ritmelli/features/conformance_test.py": (58, [HOLDS, *WALK]),
            f"{KERNEL}/state.py": (18, WALK),
        },
        ("src/ritmelli/features/conformance_test.py:59-61", f"{KERNEL}/state.py:18-20"),
    ),
}
IMPORTS = [
    "from ritmelli.features.playback.ops.started import NowPlaying",
    "from ritmelli.features.queue.ops.play_failed import play_failed",
    "from ritmelli.kernel import Outcome, State, on",
]
FLAGS = [
    "        subprocess.DETACHED_PROCESS",
    "        | subprocess.CREATE_NEW_PROCESS_GROUP",
    "        | subprocess.CREATE_NO_WINDOW",
]
UNION = [
    "origin, args = get_origin(kind), get_args(kind)",
    "if origin in (Union, UnionType):",
]
FIELDS = [
    "    level: float | None = None",
    '    step: Literal["up", "down"] | None = None',
    "",
    "    def apply(self, state: State, /) -> Outcome[VolumeSet]:",
]
STATED = {
    f"{QUEUE}/on_deck_failed.py": (
        1,
        ["from ritmelli.audio.effects import DeckFailed", *IMPORTS],
    ),
    f"{QUEUE}/on_resolve_failed.py": (1, IMPORTS),
    "src/ritmelli/ports/process/run.py": (40, ["    flags = (", *FLAGS, "    )"]),
    "src/ritmelli/ports/process/run_test.py": (
        71,
        [
            "def test_spawn_detached_stays_in_a_job_that_refuses_breakaway() -> None:",
            "    detached = (",
            *FLAGS,
            "    )",
        ],
    ),
    f"{KERNEL}/codec.py": (53, UNION),
    f"{KERNEL}/contract.py": (14, UNION),
    "src/ritmelli/features/mix/volume.py": (40, FIELDS),
    "src/ritmelli/testing_test.py": (26, ['VOLUME = """', *FIELDS, '"""']),
}
UPDATE = "src/ritmelli/update"
FIXTURE = "def url() -> Iterator[str]:"
SERVER = '    server = http.server.ThreadingHTTPServer(("127.0.0.1", 0), {})'
STARTED = "    threading.Thread(target=server.serve_forever, args=(0.05,), daemon=True).start()"
FROZEN = [
    "@pytest.fixture",
    "def frozen(tmp_path: Path, monkeypatch: pytest.MonkeyPatch) -> list[object]:",
    '    monkeypatch.setattr(sys, "frozen", True, raising=False)',
    '    monkeypatch.setattr(sys, "executable", str(tmp_path / "ritmelli.exe"))',
    '    monkeypatch.setattr(protected_folder, "unprotected_reason", lambda: None)',
]


@pytest.mark.parametrize("pr", OCCURRENCES)
def test_it_flags_each_python_occurrence(pr: str, tmp_path: Path) -> None:
    files, places = OCCURRENCES[pr]
    assert plant(tmp_path, files) == [rule.MESSAGE.format(*places)]


def test_imports_an_idiom_the_lines_of_a_test_and_its_module_level_pass(
    tmp_path: Path,
) -> None:
    assert plant(tmp_path, STATED) == []


def test_a_copy_of_80_characters_fails(tmp_path: Path) -> None:
    files = {
        f"{UPDATE}/download_refusal_test.py": (
            22,
            [FIXTURE, SERVER.format("Whole"), STARTED],
        ),
        f"{UPDATE}/download_test.py": (
            52,
            [FIXTURE, SERVER.format("Planned"), STARTED],
        ),
    }
    places = (f"{UPDATE}/download_refusal_test.py:24", f"{UPDATE}/download_test.py:54")
    assert plant(tmp_path, files) == [rule.MESSAGE.format(*places)]


def test_only_app_test_and_mic_setup_test_may_share_a_helper(tmp_path: Path) -> None:
    alone = ("src/ritmelli/app_test.py", "src/ritmelli/machine/mic_setup_test.py")
    other = "src/ritmelli/other_test.py"
    files = dict.fromkeys((*alone, other), (13, FROZEN))
    assert plant(tmp_path, files) == [
        rule.MESSAGE.format(f"{where}:14-17", f"{other}:14-17") for where in alone
    ]
