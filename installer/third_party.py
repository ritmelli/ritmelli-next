"""TERCEIROS.txt, the third-party notices the setup puts in the app folder: each part
that ships with Ritmelli, with the text of its license. build.ps1 runs it after it
freezes the exe, with the python of the build venv:

    third_party.py <dist\\ritmelli> <TERCEIROS.txt>

- the Python packages PyInstaller took: the top names in the PYZ of the exe and in
  _internal\\, each tied to the package of the venv that installed files under it. The
  text is the license files of that package, in its .dist-info or at the top of a
  folder it installs, or else installer/licenses/<name>-LICENSE*, with <name> its Name
  in lower case and _ for -;
- Python, by the LICENSE.txt of its install, and PyInstaller, whose bootloader is the
  start of ritmelli.exe;
- each part of COMPONENTS, such as the WebView2 SDK inside pywebview, whose marking
  file is in its folder of _internal\\, with the texts it names in installer/licenses/;
- each folder of _internal\\ with a font, such as ui\\src\\fonts, with the license
  texts in that folder.

A name of no package in the venv and of no folder of COMPONENTS, a package with no
license text, a folder with a font and no license text, or a library of Python in
_internal\\ whose text that LICENSE.txt lacks, stops the build rather than ship a
setup that lacks a notice. A DirectML.dll in _internal\\onnxruntime\\capi of a version
other than DIRECTML stops it too, rather than ship the terms of another version. The
repo keeps a third-party license text only for a part that ships without one.
"""

import csv
import re
import struct
import sys
from collections.abc import Iterable
from importlib.metadata import (
    Distribution,
    distribution,
    distributions,
    packages_distributions,
)
from pathlib import Path, PureWindowsPath

OURS = {"ritmelli", "icone", "microfone", "ui"}
LICENSES = Path(__file__).parent / "licenses"
DIRECTML = "1.15.4"
FIXED_FILE_INFO_SIGNATURE = b"\xbd\x04\xef\xfe"
VERSION_INFO_KEY = "VS_VERSION_INFO".encode("utf-16-le")
COMPONENTS = (
    (
        "webview/lib",
        "Microsoft.Web.WebView2.Core.dll",
        "Microsoft Edge WebView2 SDK",
        "BSD-3-Clause",
        ("webview2-LICENSE.txt", "webview2-NOTICE.txt"),
    ),
    ("bin", "deno.exe", "Deno", "MIT", ("deno-LICENSE.md",)),
    (
        "bin",
        "ffmpeg.exe",
        "FFmpeg",
        "LGPL-2.1-or-later",
        ("ffmpeg-LICENSE.txt", "ffmpeg-SOURCE.txt"),
    ),
    (
        "onnxruntime/capi",
        "DirectML.dll",
        "DirectML",
        "Microsoft DirectML license",
        ("directml-LICENSE.txt", "directml-NOTICE.txt"),
    ),
    ("models", "downbeat.onnx", "beat_this", "MIT", ("beat_this-LICENSE.txt",)),
)
LICENSE_NAME = re.compile(r"LICEN[CS]E|COPYING|NOTICE|COPYRIGHT|OFL", re.IGNORECASE)
FONTS = {".woff2", ".woff", ".ttf", ".otf"}
PYTHON_LIBRARIES = {
    "libcrypto-*.dll": "Apache License",
    "libssl-*.dll": "Apache License",
    "libffi-*.dll": "libffi - Copyright",
}
SEE = "consulte o texto / see the text"
BOOTLOADER = (
    "O bootloader do PyInstaller forma o início do ritmelli.exe; a exceção prevista na "
    "licença dele permite distribuir o programa gerado sob outra licença.\n\n"
    "The PyInstaller bootloader forms the beginning of ritmelli.exe; the exception in "
    "its license allows the generated program to be distributed under another license."
)
HEADER = (
    "Ritmelli {version}: avisos de terceiros / third-party notices\n\n"
    "O Ritmelli é software livre, distribuído sob a GPLv3 (LICENSE.txt, nesta pasta). "
    "Ele inclui programas e bibliotecas\nde outros projetos, cada um sob a sua própria "
    "licença. Este arquivo traz a lista desses componentes e, em seguida, o texto\nde "
    "cada licença.\n\n"
    "Ritmelli is free software, distributed under the GPLv3 (LICENSE.txt, in this "
    "folder). It includes software\nand libraries from other projects, each under its "
    "own license. This file lists those components, followed by\nthe text of each "
    "license.\n\n"
)

Section = tuple[str, str, str]


def read(path: Path) -> str:
    return path.read_text(encoding="utf-8", errors="replace").strip()


def frozen_names(app: Path) -> set[str]:
    """The top names of what PyInstaller took: the modules in the PYZ of the exe, and
    the folders and .pyd files in _internal\\."""
    from PyInstaller.archive.readers import CArchiveReader

    pyz = CArchiveReader(str(app / "ritmelli.exe")).open_embedded_archive("PYZ.pyz")
    names = {name.split(".")[0] for name in pyz.toc}
    for path in (app / "_internal").iterdir():
        if path.is_dir() and not path.name.endswith(".dist-info"):
            names.add(path.name)
        elif path.suffix == ".pyd":
            names.add(path.name.split(".")[0])
    return names


def python_section(app: Path) -> Section:
    """Python, by the LICENSE.txt of its install, with the text of each library of it
    that the exe carries."""
    python = Path(sys.base_prefix) / "LICENSE.txt"
    text = read(python)
    lacking = sorted(
        path.name
        for pattern, line in PYTHON_LIBRARIES.items()
        for path in (app / "_internal").glob(pattern)
        if line not in text
    )
    if lacking:
        sys.exit(
            f"{python} lacks the text of {lacking}, which the exe carries: build "
            "with the Python of python.org (UV_PYTHON=<its python.exe>)"
        )
    components = (
        "PSF-2.0 e as licenças dos seus componentes / "
        "PSF-2.0 and the licenses of its components"
    )
    return (f"Python {sys.version.split()[0]}", components, text)


def terms(package: Distribution) -> str:
    """The short name of the license, when the metadata gives one in a line."""
    metadata = package.metadata
    named = metadata.get("License-Expression") or metadata.get("License", "")
    return named if named and "\n" not in named and len(named) <= 80 else SEE


def texts(package: Distribution) -> list[tuple[str, str]]:
    """The license files at the top of each folder the package installs, such as its
    .dist-info or onnxruntime\\, and those in the licenses\\ of its .dist-info."""
    return [
        (file.as_posix(), read(Path(str(package.locate_file(file)))))
        for file in package.files or []
        if (len(file.parts) == 2 and LICENSE_NAME.search(file.name))
        or (file.parts[0].endswith(".dist-info") and "licenses" in file.parts[1:-1])
    ]


def kept(names: Iterable[str]) -> list[tuple[str, str]]:
    return [(f"installer/licenses/{name}", read(LICENSES / name)) for name in names]


def joined(found: list[tuple[str, str]]) -> str:
    return "\n\n".join(f"--- {where}\n\n{text}" for where, text in found)


def folders() -> dict[str, set[str]]:
    found: dict[str, set[str]] = {}
    for package in distributions():
        name = package.metadata["Name"]
        for path, *_ in csv.reader((package.read_text("RECORD") or "").splitlines()):
            found.setdefault(path.split("/")[0], set()).add(name)
    return found


def package_sections(names: set[str]) -> list[Section]:
    """A section for each package of the venv that a frozen name came from, and for
    PyInstaller, whose bootloader is in every exe."""
    found = {**folders(), **packages_distributions()}
    theirs = {
        name
        for name in names - OURS
        if name not in sys.stdlib_module_names
        and not name.startswith(("pyimod", "pyi_", "_pyi"))
    }
    if stray := sorted(theirs - found.keys()):
        sys.exit(f"names of no package in the venv, so of no license: {stray}")
    sections: list[Section] = []
    missing: list[str] = []
    shipped = {"pyinstaller"}.union(*(found[name] for name in theirs))
    for name in sorted(shipped, key=str.lower):
        package = distribution(name)
        base = package.metadata["Name"].replace("-", "_").lower()
        files = sorted(path.name for path in LICENSES.glob(f"{base}-LICENSE*"))
        body = joined(texts(package) or kept(files))
        if not body:
            missing.append(name)
        elif name == "pyinstaller":
            sections.append(
                (
                    f"{name} {package.version}",
                    "GPL-2.0-or-later WITH Bootloader-exception",
                    f"{BOOTLOADER}\n\n{body}",
                )
            )
        else:
            sections.append((f"{name} {package.version}", terms(package), body))
    if missing:
        sys.exit(f"packages without a license file in the venv: {missing}")
    return sections


def file_version(dll: Path) -> str:
    data = dll.read_bytes()
    _signature, _struct_version, minor, major, _revision, build = struct.unpack_from(
        "<2I4H",
        data,
        data.index(FIXED_FILE_INFO_SIGNATURE, data.index(VERSION_INFO_KEY)),
    )
    return f"{major}.{minor}.{build}"


def component_sections(app: Path) -> list[Section]:
    directml = app / "_internal" / "onnxruntime" / "capi" / "DirectML.dll"
    if directml.exists() and (version := file_version(directml)) != DIRECTML:
        sys.exit(
            f"{directml} is DirectML {version}, and installer/licenses/directml-* "
            f"hold the terms of DirectML {DIRECTML}: put there those of the NuGet "
            f"package Microsoft.AI.DirectML {version}, and set DIRECTML to {version}"
        )
    return [
        (
            f"{title} ({PureWindowsPath('_internal', folder)})",
            named,
            joined(kept(files)),
        )
        for folder, marker, title, named, files in COMPONENTS
        if (app / "_internal" / folder / marker).exists()
    ]


def font_sections(app: Path) -> list[Section]:
    inside = app / "_internal"
    sections: list[Section] = []
    for folder in sorted(
        {path.parent for path in inside.rglob("*") if path.suffix in FONTS}
    ):
        title = str(PureWindowsPath("_internal", folder.relative_to(inside)))
        found = [
            (path.relative_to(inside).as_posix(), read(path))
            for path in folder.iterdir()
            if LICENSE_NAME.search(path.name)
        ]
        if not found:
            sys.exit(f"{title} has a font but no license text")
        sections.append((title, SEE, joined(found)))
    return sections


def write(out: Path, version: str, sections: list[Section]) -> list[str]:
    """Writes the list of the parts, then the text of each, and returns the list."""
    listing = [f"  {title:<40} {named}" for title, named, _ in sections]
    rule = "=" * 100
    parts = [
        f"{rule}\n{title} ({named})\n{rule}\n\n{text}\n"
        for title, named, text in sections
    ]
    head = HEADER.format(version=version)
    out.write_text(
        head + "\n".join(listing) + "\n\n\n" + "\n\n".join(parts), encoding="utf-8-sig"
    )
    return listing


def main(args: list[str]) -> None:
    if len(args) != 2:
        sys.exit(__doc__)
    app, out = Path(args[0]), Path(args[1])
    sections = [
        python_section(app),
        *package_sections(frozen_names(app) - {folder for folder, *_ in COMPONENTS}),
        *component_sections(app),
        *font_sections(app),
    ]
    version = (app / "_internal" / "version.txt").read_text(encoding="ascii")
    listing = write(out, version, sections)
    print("\n".join(listing))
    print(f"{out}: {len(listing)} parts, {out.stat().st_size // 1024} KB")


if __name__ == "__main__":
    main(sys.argv[1:])
