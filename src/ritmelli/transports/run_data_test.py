import json
import shutil
import threading
from collections.abc import Mapping
from concurrent.futures import Future
from http.client import HTTPConnection
from pathlib import Path
from urllib.parse import urlsplit

import pytest

from ritmelli.audio.effects import PositionRead, ReadPosition
from ritmelli.kernel import Effect, Emit, Role
from ritmelli.kernel.codec import Json
from ritmelli.kernel.effect import Executor
from ritmelli.kernel.keeper import Keeper, Reply
from ritmelli.machine import single_instance
from ritmelli.ports.window import run as window
from ritmelli.storage.legacy import folder
from ritmelli.transports import run
from ritmelli.transports.run_test import asked, heard

V070 = Path(__file__).parents[1] / "storage" / "legacy" / "fixtures" / "v0.7.0"


def posted(address: str, name: str, args: dict[str, str]) -> None:
    connection = HTTPConnection(address, timeout=1)
    connection.request("POST", f"/api/command/{name}", json.dumps(args))
    connection.getresponse().read()


def test_a_setting_of_the_data_folder_joins_the_voice_effects_and_a_note_goes_to_errors(
    tmp_path: Path,
    monkeypatch: pytest.MonkeyPatch,
    capsys: pytest.CaptureFixture[str],
) -> None:
    library = tmp_path / "Ritmelli" / "library"
    library.mkdir(parents=True)
    values = {"voice.monitor_volume": 0.3, "mix.gone": 1}
    settings = {"version": 1, "values": values}
    (library / "settings.json").write_text(json.dumps(settings), "utf-8")
    monkeypatch.setattr(folder, "base", lambda: tmp_path)
    running = run.served(0)
    try:
        events = asked(f"127.0.0.1:{running.port}", "GET", "/api/events")
        voice = (heard(events), heard(events))[1]["state"]["voice"]
    finally:
        running.close()
    assert (voice["monitor_volume"], len(voice["effects"])) == (0.3, 12)
    assert capsys.readouterr().err == (
        "setting mix.gone: no slice has this field."
        " It is left out of the state, and the file keeps it.\n"
    )


@pytest.mark.parametrize("shut_down", [False, True])
def test_a_window_closed_by_hand_or_by_shutdown_saves_the_position_before_the_stop(
    shut_down: bool, tmp_path: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    shutil.copytree(V070, tmp_path, dirs_exist_ok=True)
    library = tmp_path / "Ritmelli" / "library"
    replies: list[tuple[str, Role, Future[Reply]]] = []
    stopped: list[list[tuple[str, Role, bool]]] = []
    real_mixed, real_submit, real_stop = run.mixed_executors, Keeper.submit, Keeper.stop

    def late(effect: ReadPosition, emit: Emit, /) -> None:
        threading.Timer(0.3, emit, (PositionRead(effect, 0.0),)).start()

    def mixed() -> dict[type[Effect], Executor]:
        made = real_mixed()
        return {**made, ReadPosition: made[ReadPosition]._replace(run=late)}

    def submit(
        keeper: Keeper, name: str, args: Mapping[str, Json], role: Role, id_: str, /
    ) -> Future[Reply]:
        reply = real_submit(keeper, name, args, role, id_)
        replies.append((name, role, reply))
        return reply

    def stop(keeper: Keeper) -> None:
        stopped.append([(name, role, reply.done()) for name, role, reply in replies])
        real_stop(keeper)

    def claim(name: str, /) -> str:
        return name

    def show(url: str, _title: str, /) -> None:
        address = urlsplit(url).netloc
        events = asked(address, "GET", "/api/events")
        heard(events)
        posted(address, "play", {"id": "fixture0007"})
        while heard(events)["state"]["playback"]["status"] != "playing":
            pass
        if shut_down:
            posted(address, "shutdown", {})
            window.close_asked.wait(1)

    monkeypatch.setattr(run, "PORT", 0)
    monkeypatch.setattr(run, "home_address", lambda: None)
    monkeypatch.setattr(run, "mixed_executors", mixed)
    monkeypatch.setattr(folder, "base", lambda: tmp_path)
    monkeypatch.setattr(single_instance, "claim", claim)
    monkeypatch.setattr(window, "show", show)
    monkeypatch.setattr(window, "close_asked", threading.Event())
    monkeypatch.setattr(Keeper, "submit", submit)
    monkeypatch.setattr(Keeper, "stop", stop)
    assert run.main([]) == 0
    assert stopped == [[("play", Role.PC, True), ("shutdown", Role.PC, True)]]
    saved = json.loads((library / "shelf.json").read_text("utf-8"))["records"][0]
    assert (saved["id"], saved["last_position"]) == ("fixture0007", 0.0)
