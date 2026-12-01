import importlib.util
import inspect
import subprocess
import time
from pathlib import Path

ROOT = Path(__file__).resolve().parent
MARK = "item6stall"
spec = importlib.util.spec_from_file_location("check", ROOT / "tools" / "check.py")
assert spec and spec.loader
check = importlib.util.module_from_spec(spec)
spec.loader.exec_module(check)
check.STEP_TIMEOUT = 2.0


def left() -> list[str]:
    query = (
        "Get-CimInstance Win32_Process | Where-Object { $_.Name -in @('python.exe','uv.exe')"
        f" -and $_.CommandLine -like '*{MARK}*' }} | ForEach-Object {{ \"$($_.ProcessId) $($_.Name)\" }}"
    )
    done = subprocess.run(
        ["powershell", "-NoProfile", "-Command", query],
        capture_output=True,
        text=True,
        timeout=120,
    )
    return done.stdout.split()


def stalled(seconds: int, tag: str) -> list[str]:
    code = f"import time; time.sleep({seconds})  # {MARK}-{tag}"
    return ["uv", "run", "--no-sync", "python", "-c", code]


print("main() runs each step through:", [n for n in ("ran(", "echoed(") if n in inspect.getsource(check.main)])
print("left before:", left())
for n in range(3):
    start = time.monotonic()
    try:
        check.ran(ROOT, stalled(30, f"ran{n}"), subprocess.STDOUT)
        print(f"ran() run {n}: returned with no TimeoutExpired after {time.monotonic() - start:.1f} s")
    except subprocess.TimeoutExpired:
        print(f"ran() run {n}: TimeoutExpired after {time.monotonic() - start:.1f} s")
    print("  left after:", left())
start = time.monotonic()
try:
    done = check.echoed(ROOT, stalled(20, "echoed"))
    print(f"echoed(): returned {done.returncode} with no TimeoutExpired after {time.monotonic() - start:.1f} s")
except subprocess.TimeoutExpired:
    print(f"echoed(): TimeoutExpired after {time.monotonic() - start:.1f} s")
print("left after echoed():", left())
