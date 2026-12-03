import json

import numpy as np
from numpy.typing import NDArray

from ritmelli.audio.ring import Layout, Ring
from ritmelli.audio.ring_test import NOW, Recording, opened
from ritmelli.audio.ring_test import text as text


def on_a_clock(text: str, now: list[int]) -> tuple[Ring, NDArray[np.void]]:
    _, record = opened(text)
    return Ring(record.view(np.uint8), Layout.parse(text), lambda: now[0]), record


def offsets(text: str) -> dict[str, int]:
    return {f["name"]: f["offset"] for f in json.loads(text)["MicFxAnel"]["fields"]}


def written_to(record: NDArray[np.void]) -> list[int]:
    return [address - record.ctypes.data for address, _ in Recording.writes]


def test_a_mono_write_lands_on_both_channels_keeps_the_end_that_fits_and_wraps(
    text: str,
) -> None:
    ring, record = opened(text)
    fields = offsets(text)
    track = record["pista"][0]
    voice = np.arange(1, 1001, dtype=np.float32)
    Recording.writes.clear()
    assert ring.voice_track_write(voice) == 1000
    assert written_to(record) == [
        fields["pista"],
        fields["pista"],
        fields["pista_batida"],
        fields["pista_escrito"],
    ]
    assert (track[:1000] == voice[:, None]).all()
    assert (int(record["pista_escrito"][0]), int(record["pista_batida"][0])) == (
        1000,
        NOW,
    )
    longer = np.arange(len(track) + 5, dtype=np.float32)
    assert ring.voice_track_write(longer) == len(track)
    assert (np.roll(track, -1000, axis=0) == longer[5:, None]).all()
    assert int(record["pista_escrito"][0]) == 1000 + len(track)


def test_turning_on_marks_the_start_before_the_switch_and_only_from_off(
    text: str,
) -> None:
    now = [NOW]
    ring, record = on_a_clock(text, now)
    fields = offsets(text)

    def switched(on: bool, written: int) -> tuple[int, int, int]:
        record["pista_escrito"] = written
        now[0] += 5
        Recording.writes.clear()
        ring.voice_track_on(on)
        return (
            int(record["pista_ligada"][0]),
            int(record["pista_inicio"][0]),
            int(record["pista_batida"][0]) - now[0],
        )

    assert switched(True, 700) == (1, 700, 0)
    assert written_to(record) == [
        fields["pista_batida"],
        fields["pista_inicio"],
        fields["pista_ligada"],
    ]
    assert switched(True, 900) == (1, 700, 0)
    assert switched(False, 1100) == (0, 700, 0)
    assert switched(False, 1300) == (0, 700, 0)


def test_the_voice_track_is_alive_while_on_with_a_heartbeat_under_its_limit(
    text: str,
) -> None:
    now = [NOW]
    ring, _ = on_a_clock(text, now)
    limit = json.loads(text)["constants"]["MICFX_PISTA_MS"]
    assert ring.voice_track_alive() is False
    ring.voice_track_on(True)
    now[0] += limit - 1
    assert ring.voice_track_alive() is True
    now[0] += 1
    assert ring.voice_track_alive() is False
    ring.voice_track_heartbeat()
    assert ring.voice_track_alive() is True
    ring.voice_track_on(False)
    assert ring.voice_track_alive() is False


def test_a_read_brings_the_new_voice_track_in_mono_and_skips_when_too_far_behind(
    text: str,
) -> None:
    _, record = opened(text)
    record["pista_escrito"] = 5
    ring = Ring(record.view(np.uint8), Layout.parse(text), lambda: NOW)
    track = record["pista"][0]
    track[5:8] = [[1, 3], [2, 4], [-1, 1]]
    record["pista_escrito"] = 8
    assert ring.voice_track().tolist() == [2, 3, 0]
    assert ring.voice_track().tolist() == []
    record["pista_escrito"] = 2 * len(track) - 1
    assert ring.voice_track().tolist() == []
    track[-1], track[0] = [4, 6], [8, 8]
    record["pista_escrito"] += 2
    assert ring.voice_track().tolist() == [5, 8]


def test_the_voice_track_queue_is_that_of_the_slowest_live_reader_of_the_track(
    text: str,
) -> None:
    ring, record = opened(text)
    beat = json.loads(text)["constants"]["MICFX_BATIDA_MS"]
    ring.target(7)
    record["pista_escrito"] = 1000
    slots, read = record["leitor"][0], record["pista_lido"][0]
    slots["dono"][:5] = 11, 12, 13, 14, 15
    slots["batida"][:5] = NOW, NOW, NOW - beat - 1, NOW, NOW
    slots["ep"][:5] = 7, 0, 7, 8, 7
    read[:5] = 600, 200, 100, 50, -1
    assert ring.voice_track_queued() == 800
    read[0] = 0
    assert ring.voice_track_queued() == 1000
    read[:2] = -1
    assert ring.voice_track_queued() == 0
