import contextlib
import json
import sys
import threading
from collections.abc import Mapping
from pathlib import Path
from typing import get_args

from ritmelli.kernel import Emit, runs
from ritmelli.ports.process.child import Child, open_child
from ritmelli.ports.voice_changer.effects import (
    ChildReason,
    StartVoiceChanger,
    StopVoiceChanger,
    VoiceChangerFailed,
    VoiceChangerListening,
    VoiceChangerMeasured,
)
from ritmelli.ports.voice_changer.tuning import STOP_S

REASONS: dict[str, ChildReason] = {each: each for each in get_args(ChildReason)}


def logged(line: str) -> None:
    print(f"voice changer: {line}", file=sys.stderr)


class VoiceChanger:
    def __init__(self, effect: StartVoiceChanger, emit: Emit) -> None:
        self.effect = effect
        self.emit = emit
        self.ready = threading.Event()
        self.end_known = threading.Event()

    def heard(self, line: str | None) -> None:
        if line is None:
            if not self.end_known.is_set():
                self.emit(VoiceChangerFailed(self.effect, "ended"))
            return
        match line.split():
            case ["listening", progress]:
                self.emit(VoiceChangerListening(self.effect, float(progress)))
            case ["measured", hz, _]:
                self.emit(VoiceChangerMeasured(self.effect, float(hz)))
            case ["error", reason, *_]:
                self.end_known.set()
                self.emit(VoiceChangerFailed(self.effect, REASONS.get(reason, "ended")))
            case ["ready"]:
                self.ready.set()
                logged(line)
            case _:
                logged(line)


configs: dict[str, dict[str, str]] = {}
voice_changers: list[tuple[Child, VoiceChanger]] = []


def prepare(voice_engine: Path, voices: Mapping[str, Path], layout: Path) -> None:
    shared = {"voice_engine": str(voice_engine), "layout": str(layout)}
    for voice, folder in voices.items():
        configs[voice] = {**shared, "voice": str(folder)}


def argv(config: str) -> list[str]:
    if getattr(sys, "frozen", False):
        return [sys.executable, "--voice-changer", config]
    return [sys.executable, "-m", "ritmelli.app", "--voice-changer", config]


@runs(StartVoiceChanger, rail="general")
def start_voice_changer(effect: StartVoiceChanger, emit: Emit, /) -> None:
    if (config := configs.get(effect.voice)) is None:
        emit(VoiceChangerFailed(effect, "voice"))
        return
    voice_changer = VoiceChanger(effect, emit)
    asked = json.dumps({**config, "speaker_hz": effect.speaker_hz})
    child = open_child(argv(asked), voice_changer.heard, logged, None)
    voice_changers.append((child, voice_changer))


def stop() -> None:
    while voice_changers:
        child, voice_changer = voice_changers.pop()
        voice_changer.end_known.set()
        if voice_changer.ready.is_set():
            with contextlib.suppress(OSError):
                child.send("stop")
            child.close()
            child.wait(STOP_S)
        child.kill()
        child.wait(STOP_S)


@runs(StopVoiceChanger, rail="general")
def stop_voice_changer(_effect: StopVoiceChanger, _emit: Emit, /) -> None:
    stop()
