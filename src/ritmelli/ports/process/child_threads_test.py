import sys
import threading

import pytest

from ritmelli.ports.process.child import open_child
from ritmelli.ports.process.child_test import FOREVER


@pytest.mark.timeout(5)
def test_a_child_with_no_timeout_has_no_thread_that_only_waits_for_its_end() -> None:
    before = set(threading.enumerate())
    child = open_child(
        [sys.executable, "-c", FOREVER], lambda _: None, lambda _: None, None
    )
    started = set(threading.enumerate()) - before
    child.kill()
    assert len(started) == 2
