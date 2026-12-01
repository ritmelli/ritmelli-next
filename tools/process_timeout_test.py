import pytest

pytest_plugins = ("pytester",)
OPENS = """\
import subprocess
import sys

import pytest


def test_untimed():
    subprocess.run([sys.executable, "-c", ""], check=True)


@pytest.mark.timeout(5)
def test_timed():
    subprocess.run([sys.executable, "-c", ""], check=True)
"""


@pytest.mark.timeout(5)
def test_a_test_opens_a_process_only_when_it_says_how_long_it_needs(
    pytester: pytest.Pytester, request: pytest.FixtureRequest
) -> None:
    root = request.config.rootpath / "conftest.py"
    pytester.makeconftest(root.read_text(encoding="utf-8"))
    pytester.makepyfile(OPENS)
    result = pytester.runpytest_inprocess("-v")
    result.assert_outcomes(passed=1, failed=1, errors=1)
    result.stdout.fnmatch_lines(
        [
            "*::test_untimed FAILED*",
            "*::test_timed PASSED*",
            "*Failed: subprocess.Popen opens a process*@pytest.mark.timeout(N)*",
        ]
    )
