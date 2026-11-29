from typing import Self, override


class Constant(float):
    @override
    def __new__(cls, value: float, unit: str, *, why: str) -> Self:
        return super().__new__(cls, value)

    @override
    def __init__(self, value: float, unit: str, *, why: str) -> None:
        self.unit = unit
        self.why = why

    def __getnewargs_ex__(self) -> tuple[tuple[float, str], dict[str, str]]:
        return (float(self), self.unit), {"why": self.why}
