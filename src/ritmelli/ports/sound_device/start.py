from collections.abc import Callable
from pathlib import Path
from typing import Any, NamedTuple

from ritmelli.audio.ring import Layout, Ring
from ritmelli.audio.run import attach, on_event
from ritmelli.audio.sound import Sound
from ritmelli.audio.tuning import MIC_MAX
from ritmelli.kernel import Emit
from ritmelli.ports.ffmpeg.run import decoder
from ritmelli.ports.realtime.run import above_normal, sound_thread
from ritmelli.ports.shared_memory.run import open_existing, tick_ms
from ritmelli.ports.sound_device.effects import DevicesNotOpened
from ritmelli.ports.sound_device.wasapi import Opened, open_devices, target_of_mic
from ritmelli.ports.win_volume.run import start_volume


class SoundSetup(NamedTuple):
    mic: str
    headphones: str | None
    ffmpeg: Path
    layout: Path
    m1_log: Path | None


_opened: Opened | None = None


def _active_mic() -> str | None:
    return None if _opened is None else _opened.mic


def _open(sd: Any, mic: str, headphones: str | None) -> tuple[Opened, int]:
    opened = open_devices(sd, mic, headphones, int(MIC_MAX))
    try:
        return opened, target_of_mic(opened.mic)
    except Exception:
        opened.close()
        raise


def start(post: Emit, setup: SoundSetup) -> Callable[[], None]:
    global _opened
    above_normal()
    layout = Layout.parse(setup.layout.read_text("utf-8"))

    def open_ring() -> tuple[Ring, Callable[[], None]] | None:
        mapped = open_existing(layout.map, layout.size)
        if mapped is None:
            return None
        try:
            return Ring(mapped.memory, layout, tick_ms), mapped.close
        except ValueError:
            mapped.close()
            raise

    sound = Sound(
        open_ring, decoder(setup.ffmpeg), sound_thread, on_event, setup.m1_log
    )
    import sounddevice as sd

    try:
        opened, target = _open(sd, setup.mic, setup.headphones)
    except Exception as error:
        post(DevicesNotOpened(str(error)))
    else:
        _opened = opened
        sound.use(opened.device, target)
    attach(sound, post)
    sound.start()
    stop_volume = start_volume(_active_mic, post)

    def stop() -> None:
        stop_volume()
        sound.stop()
        if _opened is not None:
            _opened.close()

    return stop
