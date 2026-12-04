import hashlib
import json
import runpy
import sys
import urllib.request
from codecs import BOM_UTF8
from io import BytesIO
from pathlib import Path

import pytest
import voices

from ritmelli.ports.voice_changer import voice_manifest
from ritmelli.ports.voice_changer.voice_manifest import (
    File,
    Release,
    Voice,
    VoiceManifest,
)

FIRST = b"# Voices License\r\n\r\n**You** may use the voices.\r\n"
SECOND = b"## Another License\n"
FIRST_SHA = hashlib.sha256(FIRST).hexdigest()
SECOND_SHA = hashlib.sha256(SECOND).hexdigest()
ENGINE_SHA = "e" * 64
VOZ_SHA = "f" * 64
RELEASES = "https://github.com/owner/voices/releases/download"


def voice(name: str, text: bytes | None) -> Voice:
    files = [File("voz.json", 100_000, VOZ_SHA)]
    if text is not None:
        files.append(File("LICENSE.md", 150_000, hashlib.sha256(text).hexdigest()))
    return Voice(name, Release(f"{name}-v1", tuple(files)))


def manifest(*each: Voice) -> VoiceManifest:
    engine = Release("engine-v1", (File("content.onnx", 1_000_000, ENGINE_SHA),))
    return VoiceManifest("owner/voices", engine, each)


TWO = manifest(voice("deep", FIRST), voice("high", SECOND))
LISTED = f"""#define VoicesMB "2"
#define VoicesList \\
  "engine-v1|content.onnx|1000000|{ENGINE_SHA};" + \\
  "deep-v1|voz.json|100000|{VOZ_SHA};" + \\
  "deep-v1|LICENSE.md|150000|{FIRST_SHA};" + \\
  "high-v1|voz.json|100000|{VOZ_SHA};" + \\
  "high-v1|LICENSE.md|150000|{SECOND_SHA};" + \\
  ""
"""


def test_the_list_has_a_line_per_file_and_the_megabytes_of_them_all() -> None:
    assert voices.voices_iss(TWO) == LISTED


def test_a_size_that_is_not_a_number_stops() -> None:
    engine = {"name": "content.onnx", "size": "1 000 000", "sha256": ENGINE_SHA}
    text = json.dumps(
        {
            "repo": "owner/voices",
            "voice_engine": {"tag": "engine-v1", "files": [engine]},
            "voices": [],
        }
    )
    stop = "the size of content.onnx in the voice manifest is not a number"
    with pytest.raises(SystemExit, match=stop):
        voices.voices_iss(voice_manifest.parse(text))


def test_a_license_with_a_byte_other_than_its_sha256_stops() -> None:
    changed = FIRST.replace(b".", b"!")
    stop = "the LICENSE.md of voice 1 does not match its sha256"
    with pytest.raises(SystemExit, match=stop):
        voices.licenses(manifest(voice("deep", FIRST)), lambda url: changed)


def test_a_license_two_voices_share_is_fetched_and_written_once() -> None:
    served = {f"{RELEASES}/deep-v1/LICENSE.md": FIRST}
    served[f"{RELEASES}/soft-v1/LICENSE.md"] = SECOND
    asked: list[str] = []

    def fetch(url: str) -> bytes:
        asked.append(url)
        return served[url]

    three = manifest(voice("deep", FIRST), voice("high", FIRST), voice("soft", SECOND))
    found = voices.licenses(three, fetch)
    assert found == {
        FIRST_SHA: "Voices License\n\nYou may use the voices.",
        SECOND_SHA: "Another License",
    }
    assert asked == [*served]


def test_a_voice_without_its_license_stops() -> None:
    stop = "voice 2 of the voice manifest has no LICENSE.md"
    with pytest.raises(SystemExit, match=stop):
        voices.licenses(
            manifest(voice("deep", FIRST), voice("high", None)), lambda url: FIRST
        )


def test_run_as_a_script_it_writes_the_list_and_the_license_in_the_folder_given(
    tmp_path: Path,
    monkeypatch: pytest.MonkeyPatch,
    capsys: pytest.CaptureFixture[str],
) -> None:
    served = {f"{RELEASES}/deep-v1/LICENSE.md": FIRST}
    served[f"{RELEASES}/high-v1/LICENSE.md"] = SECOND

    def urlopen(url: str) -> BytesIO:
        return BytesIO(served[url])

    monkeypatch.setattr(voice_manifest, "shipped", lambda: TWO)
    monkeypatch.setattr(urllib.request, "urlopen", urlopen)
    monkeypatch.setattr(sys, "argv", ["voices.py", str(tmp_path)])
    runpy.run_path(voices.__file__, run_name="__main__")
    listed, written = tmp_path / "voices.iss", tmp_path / "voices-license.txt"
    assert [listed.read_bytes()[:3], written.read_bytes()[:3]] == [BOM_UTF8] * 2
    assert listed.read_text("utf-8-sig") == LISTED
    assert written.read_text("utf-8-sig") == (
        "Voices License\n\nYou may use the voices.\n\nAnother License"
    )
    said = "the license of the voices has the sha256 of the manifest"
    assert capsys.readouterr().out == f"{said}, {FIRST_SHA}\n{said}, {SECOND_SHA}\n"
