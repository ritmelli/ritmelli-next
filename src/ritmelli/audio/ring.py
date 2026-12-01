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
