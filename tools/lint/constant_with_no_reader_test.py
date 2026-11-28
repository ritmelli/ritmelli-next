import ast
from pathlib import Path
from unittest import mock

import constant_with_no_reader as rule
import pytest

OCCURRENCES = {
    "#54": (
        "src/ritmelli/machine/installed.py",
        27,
        'APO_KEY = r"SOFTWARE\\Classes\\AudioEngine\\AudioProcessingObjects"\n',
    ),
    "#85": (
        "src/ritmelli/machine/mic_check.py",
        40,
        "def device_of(name: str) -> str:\n    return name\n",
    ),
}
LATER_READERS = {
    "#54": (
        "src/ritmelli/machine/mic_slots_test.py",
        "from ritmelli.machine.installed import ANY_NODE, APO_KEY, ASSOCIATION, CAPTURE_KEY\n",
    ),
    "#85": (
        "src/ritmelli/machine/mic_setup.py",
        (
            "from ritmelli.machine import mic_check\n"
            "devices = dict.fromkeys(map(mic_check.device_of, report.silent))\n"
        ),
    ),
}
NOT_READERS = {
    "src/ritmelli/audio/capture_test.py": (
        "def test_levels(installed, mic_check):\n"
        "    return installed.APO_KEY, mic_check.device_of\n"
    ),
    "tools/lint/ruff/I001/pr68.py": LATER_READERS["#54"][1],
}
NOT_CHECKED = {
    "src/ritmelli/limit_test.py": """\
LIMIT = 3
Target = tuple[int, str]


@pytest.fixture(autouse=True)
def no_network() -> None: ...


@pytest.fixture
def frozen() -> None: ...


def test_the_limit(frozen: None) -> None:
    assert LIMIT == 3
""",
    "src/ritmelli/audio/latency_measure.py": "def test_latency() -> None: ...\n",
    "src/ritmelli/kernel/__init__.py": "ROLES = ()\n",
    "src/ritmelli/app.py": """\
from ritmelli.kernel import ROLES


@atexit.register
def restore() -> None: ...
""",
    "tools/lint/ruff/ERA001/pr31.py": "def stop(grace: float) -> float:\n    return grace\n",
    "typings/sounddevice.pyi": "def __getattr__(name: str) -> Any: ...\n",
}


def flagged(root: Path, files: dict[str, str]) -> list[str]:
    for where, text in files.items():
        (root / where).parent.mkdir(parents=True, exist_ok=True)
        (root / where).write_text(text, "utf-8")
    with mock.patch.object(rule, "READ", rule.read_elsewhere(root)):
        return [
            f"{where}:{line}"
            for where, text in files.items()
            for line, _ in rule.check(Path(where), ast.parse(text), text)
        ]


@pytest.mark.parametrize("pr", OCCURRENCES)
def test_it_flags_each_occurrence(pr: str, tmp_path: Path) -> None:
    where, line, text = OCCURRENCES[pr]
    files = {where: "\n" * (line - 1) + text, **NOT_READERS}
    assert flagged(tmp_path, files) == [f"{where}:{line}"]


@pytest.mark.parametrize("pr", LATER_READERS)
def test_the_reader_a_later_commit_added_passes(pr: str, tmp_path: Path) -> None:
    where, _, text = OCCURRENCES[pr]
    reader, read = LATER_READERS[pr]
    assert flagged(tmp_path, {where: text, reader: read}) == []


def test_a_read_in_the_same_file_or_of_a_package_and_what_it_skips_pass(
    tmp_path: Path,
) -> None:
    assert flagged(tmp_path, NOT_CHECKED) == []


def test_an_annotated_constant_an_unasked_fixture_and_a_test_outside_the_test_files_are_flagged(
    tmp_path: Path,
) -> None:
    files = {
        "src/ritmelli/slots.py": "SLOTS: tuple[str, ...] = ()\n",
        "src/ritmelli/machine/mic_check.py": "def test_tone() -> None: ...\n",
        "src/ritmelli/machine/plug_test.py": "@pytest.fixture\ndef plug() -> None: ...\n",
    }
    assert flagged(tmp_path, files) == [
        "src/ritmelli/slots.py:1",
        "src/ritmelli/machine/mic_check.py:1",
        "src/ritmelli/machine/plug_test.py:2",
    ]
