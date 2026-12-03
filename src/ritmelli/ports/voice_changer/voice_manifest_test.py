import hashlib
import json
from pathlib import Path
from typing import Any

import pytest

from ritmelli.ports.voice_changer.voice_manifest import (
    File,
    Release,
    Voice,
    VoiceManifest,
    folders,
    missing,
    parse,
)


def sha256(name: str) -> str:
    return hashlib.sha256(name.encode()).hexdigest()


def listed(name: str, size: int) -> dict[str, object]:
    return {"name": name, "size": size, "sha256": sha256(name)}


def written() -> dict[str, Any]:
    return {
        "repo": "ritmelli/ritmelli-voices",
        "voice_engine": {
            "tag": "engine-v0.1",
            "files": [listed("LICENSE.md", 3), listed("content_fp16.onnx", 5)],
        },
        "voices": [
            {"id": "deep", "tag": "deep-v0.2", "files": [listed("decoder.onnx", 4)]},
            {"id": "high", "tag": "high-v0.2", "files": [listed("decoder.onnx", 6)]},
        ],
    }


MANIFEST = VoiceManifest(
    "ritmelli/ritmelli-voices",
    Release(
        "engine-v0.1",
        (
            File("LICENSE.md", 3, sha256("LICENSE.md")),
            File("content_fp16.onnx", 5, sha256("content_fp16.onnx")),
        ),
    ),
    (
        Voice(
            "deep",
            Release("deep-v0.2", (File("decoder.onnx", 4, sha256("decoder.onnx")),)),
        ),
        Voice(
            "high",
            Release("high-v0.2", (File("decoder.onnx", 6, sha256("decoder.onnx")),)),
        ),
    ),
)


def test_it_reads_the_voice_engine_and_each_voice_in_order() -> None:
    assert parse(json.dumps(written())) == MANIFEST


def test_a_sha256_of_63_digits_is_refused_by_its_field() -> None:
    data = written()
    data["voices"][1]["files"][0]["sha256"] = sha256("decoder.onnx")[1:]
    with pytest.raises(ValueError, match=r"^voices\[1\]\.files\[0\]\.sha256 "):
        parse(json.dumps(data))


@pytest.mark.parametrize("name", ["deep/decoder.onnx", "voice-ç.onnx"])
def test_a_name_with_a_slash_or_out_of_ascii_is_refused(name: str) -> None:
    data = written()
    data["voice_engine"]["files"][1]["name"] = name
    with pytest.raises(ValueError, match=r"^voice_engine\.files\[1\]\.name "):
        parse(json.dumps(data))


def test_a_file_absent_or_a_byte_off_is_missing(tmp_path: Path) -> None:
    sizes = {
        "engine-v0.1/LICENSE.md": 3,
        "engine-v0.1/content_fp16.onnx": 5,
        "deep-v0.2/decoder.onnx": 4,
        "high-v0.2/decoder.onnx": 6,
    }
    for name, size in sizes.items():
        (tmp_path / name).parent.mkdir(exist_ok=True)
        (tmp_path / name).write_bytes(bytes(size))
    whole = missing(MANIFEST, tmp_path)
    (tmp_path / "engine-v0.1/LICENSE.md").unlink()
    (tmp_path / "deep-v0.2/decoder.onnx").write_bytes(bytes(3))
    (tmp_path / "high-v0.2/decoder.onnx").write_bytes(bytes(7))
    off = ["engine-v0.1/LICENSE.md", "deep-v0.2/decoder.onnx", "high-v0.2/decoder.onnx"]
    assert (whole, missing(MANIFEST, tmp_path)) == ([], off)


def test_the_folders_are_named_by_the_tag_and_the_voices_kept_by_id(
    tmp_path: Path,
) -> None:
    assert folders(MANIFEST, tmp_path) == (
        tmp_path / "engine-v0.1",
        {"deep": tmp_path / "deep-v0.2", "high": tmp_path / "high-v0.2"},
    )
