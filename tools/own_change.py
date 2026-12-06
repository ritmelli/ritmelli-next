import subprocess
import sys

from check import GIT_TIMEOUT, PR_FILES

HEADERS = ("remerge ", "index ", "--- ", "+++ ")


def git(*args: str) -> list[str]:
    done = subprocess.run(
        ["git", *args], capture_output=True, check=True, timeout=GIT_TIMEOUT
    )
    return done.stdout.decode().splitlines()


def only_resolves(commit: str) -> bool:
    shown = git("show", "--remerge-diff", "--format=", "-U0", commit, *PR_FILES)
    hunk = inside = replaced = False
    for line in shown:
        if line.startswith(("diff --git ", "@@ ")):
            hunk, replaced = line.startswith("@@ "), False
        elif not hunk:
            if not line.startswith(HEADERS):
                return False
        elif line.startswith("-"):
            inside = inside or line.startswith("-<<<<<<<")
            if not inside:
                return False
            inside, replaced = not line.startswith("->>>>>>>"), True
        elif not (inside or replaced):
            return False
    return True


def own_change(base: str, head: str) -> str:
    try:
        listed = [
            line.split() for line in git("rev-list", "--parents", head, f"^{base}")
        ]
        graph = {commit: parents for commit, *parents in listed}
        commit = listed[0][0] if listed else head
        while commit in graph:
            mine = [parent for parent in graph[commit] if parent in graph]
            if len(mine) != 1 or not only_resolves(commit):
                return commit
            commit = mine[0]
    except subprocess.CalledProcessError:
        return head
    return commit


if __name__ == "__main__":
    for each in sys.stdin.read().split():
        print(own_change(sys.argv[1], each))
