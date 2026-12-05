from importlib.resources import files
from importlib.resources.abc import Traversable

import pytest

from ritmelli.ports.voice_changer import voice_manifest
from ritmelli.ports.voice_changer.voice_manifest import shipped


def test_the_manifest_of_the_package_reads_and_has_a_voice(
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    def walk_missed(anchor: str = "importlib.resources") -> Traversable:
        return files(anchor)

    monkeypatch.setattr(voice_manifest, "files", walk_missed)
    assert shipped().voices
