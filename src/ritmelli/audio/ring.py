import json
from collections.abc import Callable
from dataclasses import dataclass
from typing import Any, Self

import numpy as np
from numpy.typing import DTypeLike, NDArray

RING: dict[str, DTypeLike] = {
    "magia": "<u4",
    "versao": "<u4",
    "escrito": "<i8",
    "sem_voz": "<u4",
    "batida_app": "<i8",
    "alvo": "<u4",
    "voz_taxa": "<u4",
    "voz_escrito": "<i8",
    "preset_seq": "<u4",
    "preset_n": "<u4",
    "preset_feito": "<u4",
    "preset_erro": "<u4",
}
READER: dict[str, DTypeLike] = {
    "lido": "<i8",
    "batida": "<i8",
    "dono": "<u4",
    "ep": "<u4",
}


def laid_out(struct: Any, kinds: dict[str, DTypeLike]) -> np.dtype[np.void]:
    fields = {field["name"]: field for field in struct["fields"]}
    for name, kind in kinds.items():
        offset = fields[name]["offset"]
        size = fields[name]["size"]
        wanted = np.dtype(kind).itemsize
        if size != wanted:
            raise ValueError(
                f"{name}: {size} bytes in the layout, the sound reads {wanted}"
            )
        if wanted == 8 and offset % 8:
            raise ValueError(f"{name}: at byte {offset}, off a multiple of 8")
    return np.dtype(
        {
            "names": list(kinds),
            "formats": list(kinds.values()),
            "offsets": [fields[name]["offset"] for name in kinds],
            "itemsize": struct["size"],
        }
    )


@dataclass
class Layout:
    map: str
    magic: int
    version: int
    size: int
    constants: dict[str, int]
    ring: np.dtype[np.void]

    @classmethod
    def parse(cls, text: str) -> Self:
        data = json.loads(text)
        numbers: dict[str, int] = data["constants"]
        reader = laid_out(data["MicFxLeitor"], READER)
        frames = (numbers["MICFX_QUADROS"], numbers["MICFX_CANAIS"])
        vectors: dict[str, DTypeLike] = {
            "leitor": (reader, numbers["MICFX_LEITORES"]),
            "dados": ("<f4", frames),
            "voz": ("<f4", numbers["MICFX_VOZ_QUADROS"]),
            "preset": ("u1", numbers["MICFX_PRESET_BYTES"]),
        }
        ring = laid_out(data["MicFxAnel"], RING | vectors)
        return cls(
            data["map"], data["magic"], data["version"], ring.itemsize, numbers, ring
        )


class Ring:
    def __init__(
        self, memory: NDArray[np.uint8], layout: Layout, now_ms: Callable[[], int]
    ) -> None:
        record = memory.view(layout.ring)
        magic = int(record["magia"][0])
        version = int(record["versao"][0])
        if magic != layout.magic or version != layout.version:
            raise ValueError(
                f"the ring has magic {magic:#x} and version {version},"
                f" the layout {layout.magic:#x} and {layout.version}"
            )
        self._written: NDArray[np.int64] = record["escrito"]
        self._heartbeat: NDArray[np.int64] = record["batida_app"]
        self._mute: NDArray[np.uint32] = record["sem_voz"]
        self._target: NDArray[np.uint32] = record["alvo"]
        self._data: NDArray[np.float32] = record["dados"][0]
        self._slots: NDArray[np.void] = record["leitor"][0]
        self._voice: NDArray[np.float32] = record["voz"][0]
        self._voice_written: NDArray[np.int64] = record["voz_escrito"]
        self._voice_rate: NDArray[np.uint32] = record["voz_taxa"]
        self._voice_at = int(self._voice_written[0])
        self._seq: NDArray[np.uint32] = record["preset_seq"]
        self._preset: NDArray[np.uint8] = record["preset"][0]
        self._preset_size: NDArray[np.uint32] = record["preset_n"]
        self._preset_done: NDArray[np.uint32] = record["preset_feito"]
        self._preset_error: NDArray[np.uint32] = record["preset_erro"]
        self._beat_ms = layout.constants["MICFX_BATIDA_MS"]
        self._now_ms = now_ms

    def readers(self) -> tuple[int, ...]:
        return tuple(int(slot["dono"]) for slot in self._alive())

    def queued(self) -> int:
        alive = self._alive()
        return (
            int(self._written[0] - min(slot["lido"] for slot in alive)) if alive else 0
        )

    def write(self, block: NDArray[np.float32]) -> int:
        frames = len(self._data)
        count = max(0, min(len(block), frames - self.queued()))
        start = int(self._written[0]) % frames
        first = min(count, frames - start)
        self._data[start : start + first] = block[:first]
        self._data[: count - first] = block[first:count]
        self._written[0] += count
        return count

    def heartbeat(self, mute: bool) -> None:
        self._heartbeat[0] = self._now_ms()
        self._mute[0] = mute

    def target(self, value: int) -> None:
        self._target[0] = value

    def voice(self) -> tuple[tuple[NDArray[np.float32], ...], int]:
        start, end = self._voice_at, int(self._voice_written[0])
        self._voice_at = end
        frames = len(self._voice)
        if end <= start or end - start > frames:
            return (), self.voice_rate()
        first = start % frames
        head = self._voice[first : first + end - start]
        tail = self._voice[: end - start - len(head)]
        return ((head, tail) if len(tail) else (head,)), self.voice_rate()

    def voice_rate(self) -> int:
        return int(self._voice_rate[0])

    def preset(self, data: bytes) -> int:
        if len(data) > len(self._preset):
            raise ValueError(
                f"a preset of {len(data)} bytes, the ring takes {len(self._preset)}"
            )
        seq = int(self._seq[0])
        seq += seq & 1
        self._seq[0] = (seq + 1) & 0xFFFFFFFF
        self._preset[: len(data)] = np.frombuffer(data, np.uint8)
        self._preset_size[0] = len(data)
        self._seq[0] = seq = (seq + 2) & 0xFFFFFFFF or 2
        return seq

    def preset_state(self) -> tuple[int, int]:
        return int(self._preset_done[0]), int(self._preset_error[0])

    def _alive(self) -> list[np.void]:
        now, target = self._now_ms(), self._target[0]
        return [
            slot
            for slot in self._slots
            if slot["dono"]
            and now - slot["batida"] <= self._beat_ms
            and slot["ep"] in (target, 0)
        ]


def target_of(guid: str) -> int:
    value = 2166136261
    for char in guid.lower():
        value = ((value ^ ord(char)) * 16777619) & 0xFFFFFFFF
    return value or 1
