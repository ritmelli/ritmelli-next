import pathlib
import sys

path, old, new = sys.argv[1:]
file = pathlib.Path(path)
data = file.read_bytes()
found = data.count(old.encode())
if found != 1:
    sys.exit(f"{path}: {old!r} found {found} times, not once")
line = data[: data.index(old.encode())].count(b"\n") + 1
file.write_bytes(data.replace(old.encode(), new.encode()))
print(f"mutant {path}:{line}: {old} -> {new}")
