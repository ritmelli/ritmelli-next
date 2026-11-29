import io
import json
import sys
import threading
from http.client import HTTPConnection
from pathlib import Path
from types import SimpleNamespace
from typing import Any

import pytest

from ritmelli.transports import mock
from ritmelli.transports.http_local import REMOTE

ONE = {"qid": "q1", "ref": "mock:one", "title": "One"}


def sent(
    connection: HTTPConnection, name: str, args: dict[str, str], headers: dict[str, str]
) -> tuple[int, Any]:
    connection.request("POST", f"/api/command/{name}", json.dumps(args), headers)
    response = connection.getresponse()
    return response.status, json.loads(response.read())["data"]


def test_each_port_answers_its_role_from_memory_and_closes_when_stdin_does(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    seed = tmp_path / "seed.json"
    seed.write_text(json.dumps({"queue": {"items": [ONE]}}), "utf-8")
    pipe = io.BytesIO()
    talked: dict[str, Any] = {}

    def talk() -> str:
        ports = json.loads(pipe.getvalue())
        phone = HTTPConnection(ports["phone"].removeprefix("http://"), timeout=1)
        pc = HTTPConnection(ports["pc"].removeprefix("http://"), timeout=1)
        talked["search"] = sent(phone, "search", {"text": "one"}, {})
        talked["skip"] = sent(pc, "skip", {}, {REMOTE: ports["remote"]})
        talked["open"] = phone
        return ""

    monkeypatch.setattr(sys, "stdout", io.TextIOWrapper(pipe, "utf-8"))
    monkeypatch.setattr(sys, "stdin", SimpleNamespace(read=talk))
    assert mock.main(["--seed", str(seed)]) == 0
    assert talked["search"][0] == 200
    assert [hit["title"] for hit in talked["search"][1]["hits"]] == ["One"]
    assert talked["skip"] == (200, {"ref": "mock:one", "title": "One"})
    assert talked["open"].sock.recv(1) == b""


def test_with_no_seed_stdin_closed_at_once_exits_0_and_leaves_no_thread(
    monkeypatch: pytest.MonkeyPatch, capsys: pytest.CaptureFixture[str]
) -> None:
    before = threading.enumerate()
    monkeypatch.setattr(sys, "stdin", SimpleNamespace(read=lambda: ""))
    assert mock.main([]) == 0
    left = [each for each in threading.enumerate() if each not in before]
    for each in left:
        each.join(1)
    assert [each for each in left if each.is_alive()] == []
    assert list(json.loads(capsys.readouterr().out)) == ["pc", "phone", "remote"]


def test_a_wrong_argument_or_a_bad_seed_exits_with_2_and_says_why(
    tmp_path: Path, capsys: pytest.CaptureFixture[str]
) -> None:
    seeds = ["", '{"nope": {}}', json.dumps({"queue": {"items": [{"qid": "q1"}]}})]
    files = [tmp_path / f"{n}.json" for n in range(len(seeds))]
    for file, text in zip(files, seeds, strict=True):
        file.write_text(text, "utf-8")
    codes = [mock.main(["--seed", str(file)]) for file in files]
    assert [*codes, mock.main(["--seed"])] == [2, 2, 2, 2]
    assert capsys.readouterr().err.splitlines() == [
        "bad seed: Expecting value: line 1 column 1 (char 0)",
        "bad seed: no feature named nope has a slice",
        "bad seed: queue.items.ref is missing",
    ]
