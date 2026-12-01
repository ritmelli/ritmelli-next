from pathlib import Path

import pytest
import third_party


def app_with(tmp_path: Path, files: dict[str, str]) -> Path:
    app = tmp_path / "ritmelli"
    for name, text in files.items():
        (app / "_internal" / name).parent.mkdir(parents=True, exist_ok=True)
        (app / "_internal" / name).write_text(text)
    return app


def python_only(_app: Path) -> third_party.Section:
    return ("Python", "PSF-2.0", "psf")


def no_package(_names: set[str]) -> list[third_party.Section]:
    return []


def no_name(_app: Path) -> set[str]:
    return set()


def test_each_folder_with_a_font_gets_a_section_with_the_license_texts_in_it(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    app = app_with(
        tmp_path,
        {
            "version.txt": "0.900.1",
            "old/Old.woff": "",
            "old/Old-OFL.txt": "",
            "open/Open.otf": "",
            "open/Open-OFL.txt": "",
            "plain/Plain.ttf": "",
            "plain/Plain-OFL.txt": "",
            "ui/src/fonts/Archivo.woff2": "",
            "ui/src/fonts/Archivo-OFL.txt": "the OFL of Archivo",
        },
    )
    monkeypatch.setattr(third_party, "frozen_names", no_name)
    monkeypatch.setattr(third_party, "python_section", python_only)
    monkeypatch.setattr(third_party, "package_sections", no_package)
    out = tmp_path / "TERCEIROS.txt"
    third_party.main([str(app), str(out)])
    written = out.read_text(encoding="utf-8-sig")
    see = third_party.SEE
    titles = (
        "_internal\\old",
        "_internal\\open",
        "_internal\\plain",
        "_internal\\ui\\src\\fonts",
    )
    assert "".join(f"  {title:<40} {see}\n" for title in titles) in written
    rule = "=" * 100
    text = "--- ui/src/fonts/Archivo-OFL.txt\n\nthe OFL of Archivo"
    assert written.endswith(f"{rule}\n{titles[-1]} ({see})\n{rule}\n\n{text}\n")


def test_a_folder_with_a_font_and_no_license_text_stops_the_build(
    tmp_path: Path,
) -> None:
    app = app_with(tmp_path, {"ui/src/fonts/Archivo.woff2": ""})
    message = r"^_internal\\ui\\src\\fonts has a font but no license text$"
    with pytest.raises(SystemExit, match=message):
        third_party.font_sections(app)
