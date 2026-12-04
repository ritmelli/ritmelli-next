import math
import struct

import pytest

from ritmelli.features.voice.ops.effect import Stage, VoiceEffectDefinition, effect
from ritmelli.features.voice.ops.multiband import NUMBERS
from ritmelli.features.voice.ops.preset import DoesNotFit, preset

EVERY_PRIMITIVE = """
order = 1
group = "radio"
compensation_db = 0
name = {pt = "Todas", en = "All"}
desc = {pt = "Todas", en = "All"}
extra = [{kind = "decimator", hz = 8000}]
stage = [
    {kind = "radio"},
    {kind = "pitch", semitones = -5, window = 1536, crossfade = 768},
    {kind = "ring_mod", hz = 48.3, mix = 0.7},
    {kind = "noise_gate", floor_db = -24},
    {kind = "agc", target_db = -20, gate_db = -55, ceiling_db = 30},
    {kind = "butterworth_highpass", hz = 70, order = 4},
    {kind = "butterworth_lowpass", hz = 15000, order = 8},
    {kind = "butterworth_band", low_hz = 350, high_hz = 22000, order = 6},
    {kind = "sm58", taps = 1023},
    {kind = "multiband", cut_1_hz = 200, cut_2_hz = 1200, cut_3_hz = 5000, band_1_threshold_db = -30, band_1_ratio = 4, band_1_attack_ms = 30, band_1_release_ms = 300, band_1_gain_db = 9, band_2_threshold_db = -35, band_2_ratio = 4, band_2_attack_ms = 15, band_2_release_ms = 250, band_2_gain_db = 6, band_3_threshold_db = -45, band_3_ratio = 4, band_3_attack_ms = 8, band_3_release_ms = 200, band_3_gain_db = 8.5, band_4_threshold_db = -46, band_4_ratio = 2, band_4_attack_ms = 5, band_4_release_ms = 150, band_4_gain_db = 8},
    {kind = "fdn", size_ms = 0.03, low_seconds = 1, mid_seconds = 2, high_seconds = 0.5, low_hz = 250, high_hz = 20000, diffusion_ms = 5, steps = 6, pre_delay_ms = 0, modulation_ms = 0.25, early = 1, wet = 0.3, dry = 1},
    {kind = "fdn", size_ms = 70, low_seconds = 7.75, mid_seconds = 8.17, high_seconds = 4.43, low_hz = 250, high_hz = 4000, diffusion_ms = 90, steps = 5, pre_delay_ms = 20, modulation_ms = 0.25, early = 1, wet = 0.1855, dry = 1.4},
    {kind = "half_band_distortion", drive_db = 18, doublings = 2, taps = 63},
]
"""
WEIGHED_IN_V070 = {
    48000.0: """
22.870687333276486 -1892.7733000598819 12.312284420266883 3.122177409944431 22.211706253649417
13.653733299800173 22.342948344601982 24.924170557786653 1076.2125885752264
279.5323754612248 -48801.831825183704 95364.40651078074 16.813831933401406 7.6463143688401605
""",
    44100.0: """
22.870687333276486 -1738.4874739064726 12.312284420266883 3.122177409944431 22.211706253649417
13.651735261250515 22.07278260050109 31.913461095680756 1076.259629834696
279.4771526557534 -44824.68680645662 87634.3772556639 16.813831933401406 7.577518364910975
""",
    16000.0: """
22.870687333276486 -626.8383162370367 12.312284420266883 3.122177409944431 22.211706253649417
13.60908175834407 31.000735862667753 1076.8982535925898 278.96178816089093
-16153.626219975862 31890.36964891096 16.813831933401406 7.081834336600691
""",
}


def rows(written: bytes) -> list[list[float]]:
    found: list[list[float]] = []
    at = 80
    while at < len(written):
        code, count = struct.unpack_from("<II", written, at)
        found.append([code, count, *struct.unpack_from(f"<{count}d", written, at + 8)])
        at += 8 + 8 * count
    return found


@pytest.mark.parametrize("rate", [48000.0, 44100.0, 16000.0])
def test_each_primitive_writes_the_numbers_of_v070_at_the_rate(rate: float) -> None:
    written = preset(effect(EVERY_PRIMITIVE, "all"), rate)
    found = rows(written)
    weighed = [math.fsum(n * math.sin(i) for i, n in enumerate(r, 1)) for r in found]
    expected = list(map(float, WEIGHED_IN_V070[rate].split()))
    assert struct.unpack_from("<II", written, 32) == (1, 1)
    assert weighed == pytest.approx(expected, rel=1e-12, abs=1e-12)
    assert found[-2].count(0.0) == 30


def test_a_highpass_a_band_or_a_multiband_cut_at_049_of_the_rate_does_not_fit() -> None:
    highpass = Stage("butterworth_highpass", {"hz": 23520, "order": 2})
    band = Stage("butterworth_band", {"low_hz": 23520, "high_hz": 24000, "order": 2})
    multiband = Stage("multiband", dict.fromkeys(NUMBERS, 1) | {"cut_3_hz": 23520})
    words = ("Teste", "Test", "Teste", "Test")
    for each in (highpass, band, multiband):
        alone = VoiceEffectDefinition("test", 1, "radio", *words, 0, (each,), (), None)
        with pytest.raises(DoesNotFit, match=f"test: a {each.kind} stage does not fit"):
            preset(alone, 48000.0)
