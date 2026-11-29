import os
from collections.abc import Generator, Mapping
from contextlib import contextmanager
from typing import TypeVar, final, overload

from _pytest.compat import NotSetType

K = TypeVar("K")
V = TypeVar("V")

@final
class MonkeyPatch:
    @classmethod
    @contextmanager
    def context(cls) -> Generator[MonkeyPatch]: ...
    @overload
    def setattr(
        self,
        target: str,
        name: object,
        value: NotSetType = ...,
        raising: bool = ...,
    ) -> None: ...
    @overload
    def setattr(
        self,
        target: object,
        name: str,
        value: object,
        raising: bool = ...,
    ) -> None: ...
    def delattr(
        self,
        target: object | str,
        name: str | NotSetType = ...,
        raising: bool = ...,
    ) -> None: ...
    def setitem(self, dic: Mapping[K, V], name: K, value: V) -> None: ...
    def delitem(self, dic: Mapping[K, V], name: K, raising: bool = ...) -> None: ...
    def setenv(self, name: str, value: str, prepend: str | None = ...) -> None: ...
    def delenv(self, name: str, raising: bool = ...) -> None: ...
    def syspath_prepend(self, path: str | os.PathLike[str]) -> None: ...
    def chdir(self, path: str | os.PathLike[str]) -> None: ...
    def undo(self) -> None: ...
