import subprocess
import sys

from check import GIT_TIMEOUT, PR_FILES


def own_change(base: str, head: str) -> str:
    diff = ["git", "diff", "-U0", f"{base}...{head}", *PR_FILES]
    shown = subprocess.run(diff, capture_output=True, timeout=GIT_TIMEOUT)
    patch_id = ["git", "patch-id", "--verbatim"]
    done = subprocess.run(
        patch_id, input=shown.stdout, capture_output=True, timeout=GIT_TIMEOUT
    )
    return done.stdout.decode().split(" ")[0] or head


if __name__ == "__main__":
    for each in sys.stdin.read().split():
        print(own_change(sys.argv[1], each))
