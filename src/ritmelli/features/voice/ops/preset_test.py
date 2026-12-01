import struct

import pytest

from ritmelli.features.voice.ops.effect import Stage, VoiceEffectDefinition, effect
from ritmelli.features.voice.ops.multiband import NUMBERS
from ritmelli.features.voice.ops.preset import DoesNotFit, preset

EVERY_STAGE = """
order = 1
group = "radio"
compensation_db = -8.6
name = {pt = "Todas", en = "All"}
stage = [
    {kind = "peak", hz = 1800, gain_db = 6.4, q = 1.2},
    {kind = "low_shelf", hz = 180, gain_db = 3, q = 0.7},
    {kind = "high_shelf", hz = 8000, gain_db = -1, q = 0.7},
    {kind = "lowpass", hz = 5000},
    {kind = "gain", db = -2.3},
    {kind = "compressor", threshold_db = -24, ratio = 6, attack_ms = 2.5, release_ms = 80},
    {kind = "limiter", threshold_db = -1, release_ms = 60},
    {kind = "distortion", drive_db = 8.3},
    {kind = "bitcrush", bits = 8},
    {kind = "delay", seconds = 0.28, feedback = 0.45, mix = 0.4},
    {kind = "chorus", rate_hz = 0.6, depth = 0.15, delay_ms = 7, feedback = 0.1, mix = 0.3},
    {kind = "phaser", rate_hz = 1.2, depth = 0.8, hz = 1300, feedback = 0.1, mix = 0.6},
]
"""
FILTERS_IN_V070 = {
    48000.0: """
1 6 1 1.0686809212108817 -1.8221225936966108 0.8052176388673705 -1.8221225936966108 0.8738985600782522
1 6 1 1.0029130457299484 -1.9690411899667852 0.9667779131269941 -1.9691360738385582 0.9695960749851695
1 6 1 0.927423127200078 -0.5449378836271872 0.21236582900649614 -0.6477218050009177 0.2425728775803047
1 6 1 0.25342728698434797 0.25342728698434797 0 -0.4931454260313042 0
""",
    44100.0: """
1 6 1 1.0742214656932858 -1.8027724473276803 0.7895043910364423 -1.8027724473276803 0.863725856729728
1 6 1 1.0031709254428547 -1.9662956634082558 0.9638934769196142 -1.9664079201343991 0.9669521456363261
1 6 1 0.9303937335235172 -0.4422609775865894 0.19286964685115637 -0.5377724449133805 0.2187748477014648
1 6 1 0.2711682917536427 0.2711682917536427 0 -0.45766341649271447 0
""",
}
GAIN = Stage("gain", {"db": 1})
THE_OTHER_STAGES_IN_V070 = """
3 1 0.7673614935744729
10 4 -24 6 2.5 80
11 2 -1 60
12 1 8.300000190734863
13 1 8
14 3 0.2800000011920929 0.44999998807907104 0.4000000059604645
15 5 0.6000000238418579 0.15000000596046448 7 0.10000000149011612 0.30000001192092896
16 5 1.2000000476837158 0.800000011920929 1300 0.10000000149011612 0.6000000238418579
"""


def numbers(written: bytes) -> list[float]:
    found, at = [*struct.unpack_from("<IIddIIII5d", written)], 80
    while at < len(written):
        code, count = struct.unpack_from("<II", written, at)
        found += [code, count, *struct.unpack_from(f"<{count}d", written, at + 8)]
        at += 8 + 8 * count
    return found


def chain(*stages: Stage) -> VoiceEffectDefinition:
    return VoiceEffectDefinition("test", 1, "radio", "Teste", "Test", 0, stages, ())


@pytest.mark.parametrize("rate", [48000.0, 44100.0])
def test_each_stage_writes_the_numbers_of_v070_at_the_rate(rate: float) -> None:
    header = [0x315A5652, 1, rate, 0.37153522909717257, 1, 12, 0, 0]
    stages = FILTERS_IN_V070[rate] + THE_OTHER_STAGES_IN_V070
    expected = [*header, 1e-5, 0.99, 0.08, 10, 0.23, *map(float, stages.split())]
    written = preset(effect(EVERY_STAGE, "all"), rate)
    assert numbers(written) == pytest.approx(expected, rel=0, abs=1e-9)


def test_a_filter_cut_at_049_of_the_rate_or_above_leaves_the_chain() -> None:
    high = Stage("peak", {"hz": 23520, "gain_db": 6, "q": 1})
    steep = Stage("butterworth_lowpass", {"hz": 23520, "order": 2})
    assert preset(chain(high, steep), 48000.0) == preset(chain(), 48000.0)


def test_a_highpass_a_band_or_a_multiband_cut_at_049_of_the_rate_does_not_fit() -> None:
    highpass = Stage("butterworth_highpass", {"hz": 23520, "order": 2})
    band = Stage("butterworth_band", {"low_hz": 23520, "high_hz": 24000, "order": 2})
    multiband = Stage("multiband", dict.fromkeys(NUMBERS, 1) | {"cut_3_hz": 23520})
    for each in (highpass, band, multiband):
        with pytest.raises(DoesNotFit, match=f"test: a {each.kind} stage does not fit"):
            preset(chain(each), 48000.0)


def test_a_chain_of_32_stages_fits_and_one_of_33_does_not() -> None:
    assert numbers(preset(chain(*[GAIN] * 32), 48000.0))[5] == 32
    with pytest.raises(DoesNotFit, match=r"^test: 33 stages, over 32$"):
        preset(chain(*[GAIN] * 33), 48000.0)


def test_an_unknown_stage_or_one_with_other_numbers_raises_with_the_effect() -> None:
    with pytest.raises(ValueError, match=r"^test: no stage bandpass, only peak, low_"):
        preset(chain(Stage("bandpass", {})), 48000.0)
    with pytest.raises(ValueError, match=r"^test: a gain stage takes db\.$"):
        preset(chain(Stage("gain", {"gain_db": 1})), 48000.0)
    with pytest.raises(ValueError, match=r"^test: a radio stage takes no number\.$"):
        preset(chain(Stage("radio", {"hz": 1})), 48000.0)


def test_a_q_of_0_or_a_number_past_a_32_bit_float_raises_with_the_effect() -> None:
    flat = Stage("peak", {"hz": 1000, "gain_db": 3, "q": 0})
    huge = Stage("low_shelf", {"hz": 1e39, "gain_db": 3, "q": 1})
    said: list[str] = []
    for stage in (flat, huge):
        with pytest.raises(ValueError) as raised:
            preset(chain(stage), 48000.0)
        said.append(str(raised.value))
    assert said == [
        "test: a peak stage with {'hz': 1000, 'gain_db': 3, 'q': 0} fails: float division by zero",
        "test: a low_shelf stage with {'hz': 1e+39, 'gain_db': 3, 'q': 1} fails: float too large to pack with f format",
    ]
