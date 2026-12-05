import codecs
import functools
import re
import subprocess
import sys
import tempfile
from collections.abc import Callable, Iterator
from pathlib import PurePosixPath

SPAN = re.compile(r"`([^`]+)`")
CITATION = re.compile(r"([\w./-]*\.[A-Za-z]\w*):([1-9]\d*)(?:-([1-9]\d*))?")
VERSION = r"v\d+(?:\.\d+)*"
SAME_FILE = r"(?:\s+and\s+`:[1-9]\d*(?:-[1-9]\d*)?`)?"
TREE = rf"(?:`([0-9a-f]{{7,40}}|{VERSION})`|({VERSION}))"
OTHER_TREE = re.compile(rf"{SAME_FILE}\s+(?:of|at)\s+{TREE}")
FOR = re.compile(rf"(?:\s+(?:of|at)\s+{TREE})?\s+for\s+`([^`]+)`")
REPORTED = re.compile(r"\bcite[sd]\s+$")
RELEASES = "https://github.com/ritmelli/ritmelli.git"
GIT_TIMEOUT = 60.0
Citation = tuple[int, str, str, int, int, str | None, str | None, bool, bool]


def citations(body: str) -> Iterator[Citation]:
    for number, line in enumerate(body.replace("\r", "").split("\n"), 1):
        for span in SPAN.finditer(line):
            cited = CITATION.fullmatch(span[1])
            reported = REPORTED.search(line, 0, span.start()) is not None
            named = None if reported else FOR.match(line, span.end())
            other = OTHER_TREE.match(line, span.end())
            if cited and not (reported and other):
                path, first, last = cited.groups()
                cell = line.startswith("|")
                code = named and named[3].replace("\\|", "|" if cell else "\\|")
                tree = other and (other[1] or other[2])
                grouped = other is not None and other[0].split()[0] == "and"
                bounds = int(first), int(last or first)
                yield number, span[1], path, *bounds, tree, code, grouped, reported


def wrong(
    body: str,
    names: Callable[[str | None], list[str]],
    read: Callable[[str | None, str], list[bytes]],
) -> list[str]:
    suffixes = {PurePosixPath(name).suffix for name in names(None)}
    found: list[str] = []
    for number, text, path, first, last, tree, code, grouped, reported in citations(
        body
    ):
        if PurePosixPath(path).suffix not in suffixes:
            continue
        if grouped:
            found.append(
                f"line {number}: {text}: a group with and needs a path and a for on each range"
            )
            continue
        if not (code or reported):
            found.append(f"line {number}: {text}: a citation needs for and code")
            continue
        files = [n for n in names(tree) if n == path or n.endswith(f"/{path}")]
        contents = [read(tree, name) for name in files]
        count = max(map(len, contents), default=0)
        cited = [b"\n".join(content[first - 1 : last]) for content in contents]
        if not files and names(tree):
            found.append(f"line {number}: {text}: no such file at {tree or 'the head'}")
        elif files and last > count:
            found.append(f"line {number}: {text}: the file has {count} lines")
        elif code and files and all(code.encode() not in part for part in cited):
            found.append(f"line {number}: {text}: `{code}` is not on the cited lines")
    return found


def lines(data: bytes) -> list[bytes]:
    if data.startswith(codecs.BOM_UTF16_LE):
        data = data.decode("utf-16").encode()
    return data.splitlines()


def git(*args: str) -> bytes:
    return subprocess.run(
        ["git", *args], capture_output=True, check=True, timeout=GIT_TIMEOUT
    ).stdout


def main(head: str) -> int:
    with tempfile.TemporaryDirectory() as releases:

        def where(tree: str | None) -> list[str]:
            release = tree and re.fullmatch(VERSION, tree)
            return ["-C", f"{releases}/{tree}"] if release else []

        @functools.cache
        def names(tree: str | None) -> list[str]:
            if where(tree):
                clone = ["--depth=1", "--branch", str(tree), RELEASES, where(tree)[1]]
                command = ["git", "clone", "--quiet", "--bare", *clone]
                subprocess.run(command, check=True, timeout=GIT_TIMEOUT)
            listed = ["git", *where(tree), "ls-tree", "-r", "--name-only", tree or head]
            done = subprocess.run(
                listed, capture_output=True, check=tree is None, timeout=GIT_TIMEOUT
            )
            return done.stdout.decode().splitlines()

        def read(tree: str | None, name: str) -> list[bytes]:
            return lines(git(*where(tree), "show", f"{tree or head}:{name}"))

        found = wrong(sys.stdin.buffer.read().decode(), names, read)
    for line in found:
        print(line)
    return 1 if found else 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1]))
