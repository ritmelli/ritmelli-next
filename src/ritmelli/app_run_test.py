import pytest

from ritmelli import app


@pytest.fixture
def second(monkeypatch: pytest.MonkeyPatch) -> list[object]:
    asked: list[object] = []

    def claim(name: str, /) -> None:
        asked.append(name)

    def bring_forward(port: int, /) -> bool:
        asked.append(port)
        return True

    def served(port: int, /) -> None:
        raise AssertionError(f"a second app served on port {port}")

    monkeypatch.setattr("ritmelli.machine.single_instance.claim", claim)
    monkeypatch.setattr("ritmelli.machine.single_instance.bring_forward", bring_forward)
    monkeypatch.setattr("ritmelli.transports.run.served", served)
    monkeypatch.setattr("webbrowser.open", asked.append)
    return asked


def test_run_with_an_argument_exits_with_2_and_says_so(
    second: list[object], capsys: pytest.CaptureFixture[str]
) -> None:
    assert app.main(["--run", "x"]) == 2
    assert (capsys.readouterr().err, second) == ("--run takes no argument\n", [])


def test_a_second_run_asks_the_lock_and_the_port_of_v0_7_0(
    second: list[object],
) -> None:
    assert app.main(["--run"]) == 0
    assert second == [r"Local\Ritmelli-8799", 8799]


def test_with_no_argument_the_exe_runs_the_app_as_the_shortcut_does(
    second: list[object],
) -> None:
    assert app.main([]) == 0
    assert second == [r"Local\Ritmelli-8799", 8799]
