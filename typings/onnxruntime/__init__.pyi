from collections.abc import Sequence
from os import PathLike
from typing import Any

from numpy.typing import NDArray

class GraphOptimizationLevel:
    ORT_DISABLE_ALL: GraphOptimizationLevel

class SessionOptions:
    enable_mem_pattern: bool
    graph_optimization_level: GraphOptimizationLevel
    log_severity_level: int
    def add_free_dimension_override_by_name(
        self, dim_name: str, dim_value: int
    ) -> None: ...

class NodeArg:
    name: str
    shape: list[int | str | None]

class InferenceSession:
    def __init__(
        self,
        path_or_bytes: str | PathLike[str],
        sess_options: SessionOptions | None = None,
        providers: Sequence[str] | None = None,
    ) -> None: ...
    def get_inputs(self) -> list[NodeArg]: ...
    def get_providers(self) -> list[str]: ...
    def disable_fallback(self) -> None: ...
    def run(
        self, output_names: Sequence[str] | None, input_feed: dict[str, NDArray[Any]]
    ) -> list[NDArray[Any]]: ...

def disable_telemetry_events() -> None: ...
