from collections.abc import Callable, Iterable, Mapping

from ritmelli.features.voice.ops.effect import Stage
from ritmelli.features.voice.ops.pitch import WRITTEN_AT

DELAYED_SAMPLES: dict[str, Callable[[Mapping[str, float]], float]] = {
    "pitch": lambda numbers: 0.75 * numbers["window"],
    "half_band_distortion": lambda numbers: (
        (numbers["taps"] - 1) * (1 - 2 ** -numbers["doublings"])
    ),
}


def latency_ms(stages: Iterable[Stage]) -> float:
    delayed = [
        DELAYED_SAMPLES[each.kind](each.numbers)
        for each in stages
        if each.kind in DELAYED_SAMPLES
    ]
    return round(sum(delayed) * 1000 / WRITTEN_AT)
