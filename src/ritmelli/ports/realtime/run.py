import ctypes
from collections.abc import Callable


def sound_thread() -> Callable[[], None]:
    winmm = ctypes.WinDLL("winmm")
    avrt = ctypes.WinDLL("avrt")
    winmm.timeBeginPeriod(1)
    task = ctypes.c_ulong()
    pro_audio = ctypes.c_void_p(
        avrt.AvSetMmThreadCharacteristicsW("Pro Audio", ctypes.byref(task))
    )

    def undo() -> None:
        avrt.AvRevertMmThreadCharacteristics(pro_audio)
        winmm.timeEndPeriod(1)

    return undo


def above_normal() -> None:
    import _winapi

    kernel = ctypes.WinDLL("kernel32")
    process = ctypes.c_void_p(_winapi.GetCurrentProcess())
    if kernel.GetPriorityClass(process) == _winapi.NORMAL_PRIORITY_CLASS:
        kernel.SetPriorityClass(process, _winapi.ABOVE_NORMAL_PRIORITY_CLASS)
