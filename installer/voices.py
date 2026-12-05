import hashlib
import re
import sys
import urllib.request
from collections.abc import Callable
from pathlib import Path

from ritmelli.machine.installed import VOICES
from ritmelli.ports.voice_changer.voice_manifest import (
    VoiceManifest,
    releases,
    shipped,
)

LICENSE = "LICENSE.md"
SIZE = re.compile(r"[0-9]+")


def downloads_url(manifest: VoiceManifest) -> str:
    return f"https://github.com/{manifest.repo}/releases/download"


def voices_iss(manifest: VoiceManifest) -> str:
    files = [
        (release.tag, file) for release in releases(manifest) for file in release.files
    ]
    for _, file in files:
        if not SIZE.fullmatch(repr(file.size)):
            sys.exit(
                f"the size of {file.name} in the voice manifest is not a whole number"
            )
    megabytes = round(sum(file.size for _, file in files) / 1e6)
    lines = [f'  "{tag}|{file.name}|{file.sha256};" + \\' for tag, file in files]
    copies = [
        f'Source: "{{tmp}}\\voices-{tag}-{file.name}"; DestName: "{file.name}"; '
        f'DestDir: "{{app}}\\{VOICES}\\{tag}"; ExternalSize: {file.size}; '
        "Flags: external ignoreversion; "
        f"Check: VoiceMissing('{tag}\\{file.name}', '{file.sha256}')"
        for tag, file in files
    ]
    return "\n".join(
        [
            f'#define VoicesMB "{megabytes}"',
            f'#define VoicesUrl "{downloads_url(manifest)}"',
            "#define VoicesList \\",
            *lines,
            '  ""',
            "",
            "[Files]",
            *copies,
            "",
        ]
    )


def licenses(manifest: VoiceManifest, fetch: Callable[[str], bytes]) -> dict[str, str]:
    texts: dict[str, str] = {}
    for n, voice in enumerate(manifest.voices, 1):
        found = [file.sha256 for file in voice.release.files if file.name == LICENSE]
        if not found:
            sys.exit(f"voice {n} of the voice manifest has no {LICENSE}")
        if found[0] not in texts:
            tag = voice.release.tag
            body = fetch(f"{downloads_url(manifest)}/{tag}/{LICENSE}")
            digest = hashlib.sha256(body).hexdigest()
            if digest != found[0]:
                sys.exit(f"the {LICENSE} of voice {n} does not match its sha256")
            texts[digest] = plain(body.decode())
    return texts


def plain(markdown: str) -> str:
    return "\n".join(
        re.sub(r"^#+\s*", "", line).replace("**", "") for line in markdown.splitlines()
    )


def fetched(url: str) -> bytes:
    with urllib.request.urlopen(url) as response:
        return response.read()


def main(folder: Path) -> None:
    manifest = shipped()
    (folder / "voices.iss").write_text(voices_iss(manifest), encoding="utf-8-sig")
    texts = licenses(manifest, fetched)
    for sha256 in texts:
        print(f"the license of the voices has the sha256 of the manifest, {sha256}")
    (folder / "voices-license.txt").write_text(
        "\n\n".join(texts.values()), encoding="utf-8-sig"
    )


if __name__ == "__main__":
    main(Path(sys.argv[1]))
