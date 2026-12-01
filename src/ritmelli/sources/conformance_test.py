import json
import pkgutil
import queue
from pathlib import Path

import pytest

import ritmelli
from ritmelli import sources
from ritmelli.ports.process.child import open_child
from ritmelli.sources import child

FOUND = [
    module.name.split(".")[-2]
    for module in pkgutil.walk_packages(sources.__path__, f"{sources.__name__}.")
    if module.name.endswith(".source")
]
assert FOUND


@pytest.mark.timeout(10)
@pytest.mark.parametrize("name", FOUND)
def test_a_source_answers_through_its_child_and_quits_when_its_input_closes(
    name: str, monkeypatch: pytest.MonkeyPatch
) -> None:
    monkeypatch.setenv("PYTHONPATH", str(Path(ritmelli.__file__).parents[1]))
    heard: queue.SimpleQueue[str] = queue.SimpleQueue()
    running = open_child(
        child.argv(name), lambda line: heard.put(line or ""), lambda _: None, None
    )
    running.send(json.dumps({"id": 1, "op": "conformance"}))
    unknown = {"id": 1, "error": "unknown request: conformance", "keep": True}
    assert json.loads(heard.get(timeout=2)) == unknown
    running.send(json.dumps({"id": 2, "op": "resolve", "target": ""}))
    refused = json.loads(heard.get(timeout=1))
    assert (refused["id"], refused["keep"]) == (2, True)
    assert refused["error"] != "unknown request: resolve"
    running.close()
    assert (heard.get(timeout=1), running.wait(1.0)) == ("", 0)
