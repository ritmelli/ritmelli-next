import ctypes
import sys
from pathlib import Path

import numpy as np
from numpy.typing import NDArray


class Chain:
    def __init__(self, dll: ctypes.CDLL, handle: int) -> None:
        self._dll = dll
        self._handle = ctypes.c_void_p(handle)

    def process(self, block: NDArray[np.float32]) -> bool:
        return bool(self._dll.voz_processa(self._handle, block.ctypes, len(block)))

    def close(self) -> None:
        self._dll.voz_destroi(self._handle)
        self._handle = ctypes.c_void_p()


class VoiceDll:
    def __init__(self, dll: ctypes.CDLL) -> None:
        self._dll = dll

    def chain(self, preset: bytes, rate: int) -> Chain | int:
        refused = ctypes.c_uint32()
        handle = self._dll.voz_cria(
            preset, len(preset), ctypes.c_double(rate), ctypes.byref(refused)
        )
        return Chain(self._dll, handle) if handle else refused.value


def voice_dll() -> VoiceDll | None:
    if getattr(sys, "frozen", False):
        folder = Path(sys.executable).parent / "_internal" / "microfone"
    else:
        folder = Path(__file__).parents[4] / "filter" / "apo" / "saida"
    try:
        dll = ctypes.WinDLL(str(folder / "voz.dll"))
    except OSError:
        return None
    dll.voz_cria.restype = ctypes.c_void_p
    return VoiceDll(dll)
