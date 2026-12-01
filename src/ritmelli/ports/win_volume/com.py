import ctypes
import sys
import threading

MTA = 0
STA = 2
RPC_E_CHANGED_MODE = 0x80010106 - (1 << 32)

_entered = threading.local()


def enter_com() -> None:
    if not hasattr(_entered, "mode"):
        result: int = ctypes.windll.ole32.CoInitializeEx(None, MTA)
        if result == RPC_E_CHANGED_MODE:
            _entered.mode = STA
        elif result < 0:
            raise ctypes.WinError(result)
        else:
            _entered.mode = MTA
    sys.__dict__["coinit_flags"] = _entered.mode
