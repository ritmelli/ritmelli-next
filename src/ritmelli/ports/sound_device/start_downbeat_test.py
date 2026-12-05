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


def test_the_sound_starts_with_the_model_of_the_setup_opened_on_the_cpu(
    monkeypatch: pytest.MonkeyPatch, layout: Path, request: pytest.FixtureRequest
) -> None:
    opened, made, begin, models = mock.Mock(), mock.Mock(), Sound.start, list[object]()

    def started(sound: Sound) -> None:
        models.append(sound.downbeat)
        begin(sound)

    monkeypatch.setattr("ritmelli.ports.onnx.session.on_cpu", opened)
    monkeypatch.setattr(start, "Downbeat", made)
    monkeypatch.setattr(Sound, "start", started)
    Pc(monkeypatch, None, voiced(lambda: None), 0)
    setup = SoundSetup(UMC, None, FFMPEG, layout, None, MODEL, None)
    request.addfinalizer(start.start(list[Event]().append, setup))
    assert opened.call_args_list == [mock.call(MODEL, 2)]
    run = opened.return_value.run
    assert (made.call_args_list, models) == ([mock.call(run)], [made.return_value])
