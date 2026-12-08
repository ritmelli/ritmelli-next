from pathlib import Path
from unittest import mock

import pytest

from ritmelli.ports.onnx import downbeat
from ritmelli.ports.sound_device.tuning import MODEL_THREADS

MODEL = Path("downbeat.onnx")
NOT_LOADED = ImportError("DLL load failed while importing onnxruntime_pybind11_state")


@pytest.mark.parametrize(
    ("path", "has_session", "error"),
    [
        (MODEL, True, None),
        (MODEL, False, None),
        (MODEL, False, NOT_LOADED),
        (None, False, None),
    ],
)
def test_open_downbeat_opens_on_cpu_or_returns_none(
    monkeypatch: pytest.MonkeyPatch,
    capsys: pytest.CaptureFixture[str],
    path: Path | None,
    has_session: bool,
    error: ImportError | None,
) -> None:
    session = mock.Mock() if has_session else None
    opened = mock.Mock(return_value=session, side_effect=error)
    made = mock.Mock()
    monkeypatch.setattr("ritmelli.ports.onnx.session.on_cpu", opened)
    monkeypatch.setattr(downbeat, "Downbeat", made)
    result = downbeat.open_downbeat(path)
    err, raised = capsys.readouterr().err, error is not None
    traced = ("Traceback" in err, f"ImportError: {NOT_LOADED}\n" in err)
    asked = [] if path is None else [mock.call(MODEL, int(MODEL_THREADS))]
    built = [mock.call(session.run)] if session is not None and not raised else []
    assert opened.call_args_list == asked
    assert (made.call_args_list, result, traced) == (
        built,
        made.return_value if built else None,
        (raised, raised),
    )
