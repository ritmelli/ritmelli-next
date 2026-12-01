from pathlib import Path

import pytest
import third_party
from third_party_test import venv

DENO = ("bin", "deno.exe", "Deno", "MIT", ("proxy_tools-LICENSE.txt",))


def frozen(_app: Path) -> set[str]:
    return {"ritmelli", "bin"}


def test_a_part_of_components_gets_its_section_only_when_its_marker_is_in_the_app(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    venv(tmp_path / "site", {"pyinstaller": "COPYING.txt"}, monkeypatch)
    python = tmp_path / "python"
    python.mkdir()
    (python / "LICENSE.txt").write_text("the license of Python\n")
    monkeypatch.setattr(third_party.sys, "base_prefix", str(python))
    monkeypatch.setattr(third_party, "frozen_names", frozen)
    monkeypatch.setattr(third_party, "COMPONENTS", (*third_party.COMPONENTS, DENO))
    app, out = tmp_path / "ritmelli", tmp_path / "TERCEIROS.txt"
    lib = app / "_internal" / "webview" / "lib"
    lib.mkdir(parents=True)
    (app / "_internal" / "bin").mkdir()
    (app / "_internal" / "bin" / "deno.exe").write_bytes(b"")
    (app / "_internal" / "version.txt").write_text("0.900.1")
    third_party.main([str(app), str(out)])
    assert "WebView2" not in out.read_text(encoding="utf-8-sig")
    (lib / "Microsoft.Web.WebView2.Core.dll").write_bytes(b"")
    third_party.main([str(app), str(out)])
    written = out.read_text(encoding="utf-8-sig")
    title = "Microsoft Edge WebView2 SDK (_internal\\webview\\lib)"
    assert f"  {title:<40} BSD-3-Clause\n" in written
    assert "--- installer/licenses/webview2-LICENSE.txt\n\nCopyright (C)" in written
    assert "--- installer/licenses/webview2-NOTICE.txt\n\nNOTICES AND" in written
    assert "Deno (_internal\\bin)" in written
