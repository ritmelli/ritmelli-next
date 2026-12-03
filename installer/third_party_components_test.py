import struct
from pathlib import Path

import pytest
import third_party
from third_party_test import venv


def frozen(_app: Path) -> set[str]:
    return {"bin"}


def dll(major: int, minor: int, build: int) -> bytes:
    fixed = struct.pack("<4I", 0xFEEF04BD, 0x10000, major << 16 | minor, build << 16)
    return b"MZ" + fixed[:4] + "VS_VERSION_INFO".encode("utf-16-le") + fixed


def app_with_python(tmp_path: Path, monkeypatch: pytest.MonkeyPatch) -> Path:
    venv(tmp_path / "site", {"pyinstaller": "COPYING.txt"}, monkeypatch)
    python = tmp_path / "python"
    python.mkdir()
    (python / "LICENSE.txt").write_text("the license of Python\n")
    monkeypatch.setattr(third_party.sys, "base_prefix", str(python))
    monkeypatch.setattr(third_party, "frozen_names", frozen)
    app = tmp_path / "ritmelli"
    (app / "_internal" / "bin").mkdir(parents=True)
    (app / "_internal" / "version.txt").write_text("0.900.1")
    return app


def test_a_part_of_components_gets_its_section_only_when_its_marker_is_in_the_app(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    app, out = app_with_python(tmp_path, monkeypatch), tmp_path / "TERCEIROS.txt"
    lib = app / "_internal" / "webview" / "lib"
    lib.mkdir(parents=True)
    third_party.main([str(app), str(out)])
    assert "WebView2" not in out.read_text(encoding="utf-8-sig")
    (lib / "Microsoft.Web.WebView2.Core.dll").write_bytes(b"")
    capi = app / "_internal" / "onnxruntime" / "capi"
    capi.mkdir(parents=True)
    (capi / "DirectML.dll").write_bytes(dll(1, 15, 4))
    third_party.main([str(app), str(out)])
    written = out.read_text(encoding="utf-8-sig")
    title = "Microsoft Edge WebView2 SDK (_internal\\webview\\lib)"
    assert f"  {title:<40} BSD-3-Clause\n" in written
    assert "--- installer/licenses/webview2-LICENSE.txt\n\nCopyright (C)" in written
    assert "--- installer/licenses/webview2-NOTICE.txt\n\nNOTICES AND" in written
    title = "DirectML (_internal\\onnxruntime\\capi)"
    assert f"  {title:<40} Microsoft DirectML license\n" in written
    assert "--- installer/licenses/directml-LICENSE.txt\n\nMICROSOFT" in written
    assert "--- installer/licenses/directml-NOTICE.txt\n\nTHIRD PARTY" in written


def test_deno_ffmpeg_and_the_downbeat_model_get_the_texts_the_repo_keeps(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    app, out = app_with_python(tmp_path, monkeypatch), tmp_path / "TERCEIROS.txt"
    for name in ("deno.exe", "ffmpeg.exe"):
        (app / "_internal" / "bin" / name).write_bytes(b"")
    (app / "_internal" / "models").mkdir()
    (app / "_internal" / "models" / "downbeat.onnx").write_bytes(b"")
    third_party.main([str(app), str(out)])
    written = out.read_text(encoding="utf-8-sig")
    assert "\nDeno (_internal\\bin) (MIT)\n" in written
    assert "\nFFmpeg (_internal\\bin) (LGPL-2.1-or-later)\n" in written
    assert "\nbeat_this (_internal\\models) (MIT)\n" in written
    assert "--- installer/licenses/deno-LICENSE.md\n\nMIT License" in written
    assert "--- installer/licenses/ffmpeg-LICENSE.txt\n\nGNU LESSER" in written
    assert "--- installer/licenses/ffmpeg-SOURCE.txt\n\nffmpeg 9.0.2" in written
    assert "--- installer/licenses/beat_this-LICENSE.txt\n\ndownbeat.onnx:" in written
    assert "for v0.7.0.\n\nMIT License\n\nCopyright (c) 2024 Institute" in written


def test_a_directml_of_another_version_than_its_texts_stops_the_build(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    app, out = app_with_python(tmp_path, monkeypatch), tmp_path / "TERCEIROS.txt"
    capi = app / "_internal" / "onnxruntime" / "capi"
    capi.mkdir(parents=True)
    (capi / "DirectML.dll").write_bytes(dll(1, 16, 2))
    with pytest.raises(
        SystemExit, match=r"is DirectML 1\.16\.2, .* DirectML 1\.15\.4:"
    ):
        third_party.main([str(app), str(out)])
