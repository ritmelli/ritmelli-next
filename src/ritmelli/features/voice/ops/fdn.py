import math

LINES = 8
NUMBERS = tuple(
    "size_ms low_seconds mid_seconds high_seconds low_hz high_hz diffusion_ms steps"
    " pre_delay_ms modulation_ms early wet dry".split()
)
GOLDEN = (5**0.5 - 1) / 2
SIGNS = (
    (1, -1, 1, 1, -1, -1, 1, -1),
    (-1, 1, 1, -1, 1, 1, -1, -1),
    (1, 1, -1, -1, -1, 1, 1, -1),
    (-1, -1, 1, -1, 1, -1, 1, 1),
    (1, -1, -1, 1, 1, -1, -1, 1),
    (-1, 1, -1, 1, -1, -1, 1, 1),
)
OUT = (1, 1, 1, 1, 1, 1, -1, -1)
LFO_HZ = (0.31, 0.43, 0.53, 0.61, 0.71, 0.79, 0.89, 0.97)


def fdn(rate: float, *numbers: float) -> list[float]:
    size_ms, *seconds, low_hz, high_hz, diffusion_ms = numbers[:7]
    steps, pre_delay_ms, modulation_ms, early, wet, dry = numbers[7:]
    ms = rate / 1000
    written: list[float] = [round(pre_delay_ms * ms), steps]
    spread = diffusion_ms / 2
    for step in range(int(steps)):
        places = [(GOLDEN * (c + 3 * step) + 1 / 2) % 1 for c in range(LINES)]
        written += [round(spread * (c + p) / LINES * ms) for c, p in enumerate(places)]
        written += SIGNS[step]
        spread /= 2
    lines = [_near_prime(round(size_ms * 2 ** (c / LINES) * ms)) for c in range(LINES)]
    written += lines
    for n in lines:
        low, g, high = (10 ** (-3 * n / (t * rate)) for t in seconds)
        b0, b1, a1 = _shelf(low / g, 1.0, low_hz, rate)
        c0, c1, e1 = _shelf(1.0, high / g, high_hz, rate)
        written += [g * b0 * c0, g * (b0 * c1 + b1 * c0), g * b1 * c1, a1 + e1, a1 * e1]
    periods = [round(rate / hz) for hz in LFO_HZ]
    return [*written, modulation_ms * ms, *periods, *OUT, early, wet, dry]


def _shelf(lo: float, hi: float, hz: float, rate: float) -> tuple[float, float, float]:
    k = math.tan(math.pi * min(hz, 0.45 * rate) / rate) * math.sqrt(hi / lo)
    return (hi + lo * k) / (1 + k), (lo * k - hi) / (1 + k), (k - 1) / (1 + k)


def _near_prime(n: int) -> int:
    for distance in range(n):
        for k in (n - distance, n + distance):
            if k >= 2 and all(k % d for d in range(2, math.isqrt(k) + 1)):
                return k
    return 2
