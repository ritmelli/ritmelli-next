import runpy
import shutil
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
}
IMPORTS = [
    "from ritmelli.features.playback.ops.started import NowPlaying",
    "from ritmelli.features.queue.ops.play_failed import play_failed",
    "from ritmelli.kernel import Outcome, State, on",
]
RESOLVE = [
    "from ritmelli.kernel import Emit, runs",
    "from ritmelli.sources.effects import (",
    "    Hit,",
    "    Resolve,",
    "    Resolved,",
    "    ResolveFailed,",
    "    SearchFailed,",
    "    SearchTracks,",
    "    TracksFound,",
    ")",
    "",
    "",
    '@runs(Resolve, rail="sources")',
    "def resolve(effect: Resolve, emit: Emit, /) -> None:",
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
    f"{QUEUE}/on_deck_failed.py": (1, IMPORTS),
    f"{QUEUE}/on_resolve_failed.py": (1, IMPORTS),
    "src/ritmelli/sources/mock.py": (1, RESOLVE),
    "src/ritmelli/sources/run.py": (1, RESOLVE),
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
STARTED = "    threading.Thread(target=server.serve_forever, args=(0.05,), daemon=True).start()"
FROZEN = [
    '    monkeypatch.setattr(sys, "frozen", True, raising=False)',
    '    monkeypatch.setattr(sys, "executable", str(tmp_path / "ritmelli.exe"))',
    '    monkeypatch.setattr(protected_folder, "unprotected_reason", lambda: None)',
]
FIXTURE = "def {}(tmp_path: Path, monkeypatch: pytest.MonkeyPatch) -> list[object]:"


@pytest.mark.parametrize("pr", OCCURRENCES)
def test_it_flags_each_python_occurrence(pr: str, tmp_path: Path) -> None:
    files, places = OCCURRENCES[pr]
    assert plant(tmp_path, files) == [rule.MESSAGE.format(*places)]


def test_imports_decorators_an_idiom_and_what_a_test_states_pass(
    tmp_path: Path,
) -> None:
    assert plant(tmp_path, STATED) == []


def test_a_copy_of_80_characters_fails(tmp_path: Path) -> None:
    files = {
        "src/ritmelli/update/download.py": (54, [STARTED]),
        "src/ritmelli/update/run.py": (54, [STARTED]),
    }
    places = ("src/ritmelli/update/download.py:54", "src/ritmelli/update/run.py:54")
    assert plant(tmp_path, files) == [rule.MESSAGE.format(*places)]


def test_only_the_frozen_copy_of_app_test_and_mic_setup_test_passes(
    tmp_path: Path,
) -> None:
    alone = ("src/ritmelli/app_test.py", "src/ritmelli/machine/mic_setup_test.py")
    later = [FIXTURE.format("frozen"), *FROZEN, "", "", FIXTURE.format("pc"), *FROZEN]
    files = {alone[0]: (29, later), alone[1]: (53, [FIXTURE.format("pc"), *FROZEN])}
    plant(tmp_path, files)
    (lint := tmp_path / "tools" / "lint").mkdir(parents=True)
    shutil.copy(rule.ROOT / "pytest.ini", tmp_path)
    places = (f"{alone[0]}:35-38", f"{alone[1]}:53-56")
    found = runpy.run_path(str(shutil.copy(rule.__file__, lint)))["FOUND"]
    assert found == [rule.MESSAGE.format(*places)]
