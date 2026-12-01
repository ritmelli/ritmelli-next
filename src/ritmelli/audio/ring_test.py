import json
from typing import Any, ClassVar

import numpy as np
import pytest
from numpy.typing import NDArray

from ritmelli.audio.ring import Layout, Ring, target_of

NOW = 10_000


class Recording(np.ndarray[tuple[int, ...], np.dtype[np.uint8]]):
    writes: ClassVar[list[int]] = []

    def __setitem__(self, key: Any, value: Any, /) -> None:
        Recording.writes.append(self.ctypes.data)
        super().__setitem__(key, value)


@pytest.fixture
def text(pytestconfig: pytest.Config) -> str:
    return (pytestconfig.rootpath / "filter/abi/ring.layout.json").read_text("utf-8")


def opened(text: str) -> tuple[Ring, NDArray[np.void]]:
    layout = Layout.parse(text)
    memory = np.zeros(layout.size, np.uint8).view(Recording)
    record = memory.view(layout.ring)
    record["magia"], record["versao"] = layout.magic, layout.version
    return Ring(memory, layout, lambda: NOW), record


def test_the_layout_of_main_parses_and_a_field_of_another_form_is_refused(
    text: str,
) -> None:
    data = json.loads(text)
    layout = Layout.parse(text)
    assert (layout.map, layout.size) == (data["map"], data["MicFxAnel"]["size"])
    moved = text.replace('"escrito", "offset": 24', '"escrito", "offset": 26')
    with pytest.raises(ValueError, match=r"^escrito: at byte 26, off a multiple of 8$"):
        Layout.parse(moved)
    cut = text.replace('"size": 262144', '"size": 262140')
    with pytest.raises(ValueError, match=r"^dados: 262140 bytes in the layout"):
        Layout.parse(cut)


def test_a_ring_of_another_magic_or_version_is_refused_and_nothing_is_written(
    text: str,
) -> None:
    layout = Layout.parse(text)
    memory = np.zeros(layout.size, np.uint8)
    record = memory.view(layout.ring)
    record["magia"], record["versao"] = layout.magic, layout.version + 1
    with pytest.raises(ValueError, match=f"and version {layout.version + 1},"):
        Ring(memory, layout, lambda: NOW)
    record["magia"], record["versao"] = layout.magic + 1, layout.version
    before = memory.copy()
    with pytest.raises(ValueError, match=f"has magic {layout.magic + 1:#x} and"):
        Ring(memory, layout, lambda: NOW)
    assert (memory == before).all()


def test_write_fills_to_the_slowest_reader_wraps_and_counts_the_frames_last(
    text: str,
) -> None:
    ring, record = opened(text)
    assert ring.queued() == 0
    fields = {f["name"]: f["offset"] for f in json.loads(text)["MicFxAnel"]["fields"]}
    data = record["dados"][0]
    start = 3 * len(data) - 100
    record["escrito"] = start
    slots = record["leitor"][0]
    slots["dono"][0], slots["batida"][0], slots["lido"][0] = 1, NOW, start
    block = np.arange(960, dtype=np.float32).reshape(480, 2)
    Recording.writes.clear()
    assert ring.write(block) == 480
    at = [address - record.ctypes.data for address in Recording.writes]
    assert at == [fields["dados"], fields["dados"], fields["escrito"]]
    assert (data[-100:] == block[:100]).all()
    assert (data[:380] == block[100:]).all()
    assert (int(record["escrito"][0]), ring.queued()) == (start + 480, 480)
    slots["lido"][0] = start + 480 - len(data) - 1
    assert ring.write(block) == 0
    assert int(record["escrito"][0]) == start + 480


def test_a_reader_counts_alive_on_the_target_or_on_no_target(text: str) -> None:
    ring, record = opened(text)
    beat = json.loads(text)["constants"]["MICFX_BATIDA_MS"]
    ring.target(7)
    slots = record["leitor"][0]
    slots["dono"][:5] = 11, 12, 13, 14, 0
    slots["batida"][:5] = NOW - beat, NOW - beat - 1, NOW, NOW, NOW
    slots["ep"][:5] = 7, 7, 8, 0, 7
    assert ring.readers() == (11, 14)


def test_the_heartbeat_writes_the_time_and_the_cut_voice(text: str) -> None:
    ring, record = opened(text)
    ring.heartbeat(True)
    assert (int(record["batida_app"][0]), int(record["sem_voz"][0])) == (NOW, 1)


def test_target_of_is_the_hash_of_the_filter_and_never_0(text: str) -> None:
    pairs = [(h["id"], h["value"]) for h in json.loads(text)["hash"]]
    assert [(guid, target_of(guid)) for guid, _ in pairs] == pairs
    assert len(pairs) == 2
    assert target_of("ec3--d4d") == 1
