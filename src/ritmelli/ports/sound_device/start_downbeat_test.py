import sys
from pathlib import Path
from unittest import mock

import pytest

from ritmelli.audio.sound import Sound
from ritmelli.kernel import Event
from ritmelli.ports.sound_device import start
from ritmelli.ports.sound_device.start import SoundSetup
from ritmelli.ports.sound_device.start_test import FFMPEG, MODEL, UMC, Pc, voiced
from ritmelli.ports.sound_device.start_test import layout as layout

pytestmark = pytest.mark.skipif(sys.platform != "win32", reason="Windows audio devices")

NOT_LOADED = ImportError("DLL load failed while importing onnxruntime_pybind11_state")


@pytest.mark.parametrize("error", [None, NOT_LOADED])
def test_the_sound_starts_with_the_model_of_the_setup_or_none_when_it_does_not_open(
    monkeypatch: pytest.MonkeyPatch,
    layout: Path,
    request: pytest.FixtureRequest,
    capsys: pytest.CaptureFixture[str],
    error: ImportError | None,
) -> None:
    opened, made, models = mock.Mock(side_effect=error), mock.Mock(), list[object]()
    begin = Sound.start

    def started(sound: Sound) -> None:
        models.append(sound.downbeat)
        begin(sound)

    monkeypatch.setattr("ritmelli.ports.onnx.session.on_cpu", opened)
    monkeypatch.setattr(start, "Downbeat", made)
    monkeypatch.setattr(Sound, "start", started)
    Pc(monkeypatch, None, voiced(lambda: None), 0)
    setup = SoundSetup(UMC, None, FFMPEG, layout, None, MODEL, None)
    request.addfinalizer(start.start(list[Event]().append, setup))
    traced = f"ImportError: {NOT_LOADED}\n" in capsys.readouterr().err
    assert opened.call_args_list == [mock.call(MODEL, 2)]
    built = [] if error else [mock.call(opened.return_value.run)]
    given = [None] if error else [made.return_value]
    assert (made.call_args_list, models, traced) == (built, given, error is not None)
