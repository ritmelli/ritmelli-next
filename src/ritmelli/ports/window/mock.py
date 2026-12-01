from ritmelli.kernel import Emit, runs
from ritmelli.ports.window.effects import CloseWindow, RaiseWindow, WindowRaised

closes: list[CloseWindow] = []


@runs(RaiseWindow, rail="general")
def raise_window(effect: RaiseWindow, emit: Emit, /) -> None:
    emit(WindowRaised(effect))


@runs(CloseWindow, rail="general")
def close_window(effect: CloseWindow, _emit: Emit, /) -> None:
    closes.append(effect)
