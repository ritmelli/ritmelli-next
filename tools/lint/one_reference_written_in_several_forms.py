import ast
import re
from pathlib import Path

FEATURES = "src/ritmelli/features"
CITATION = r"[\w./-]+\.[A-Za-z]\w*:[1-9]\d*(?:-[1-9]\d*)?"
THE_FORM = re.compile(rf"`{CITATION}` of `v0\.7\.0`")
LEFT_OVER = re.compile(CITATION)
MESSAGE = "a citation of v0.7.0 in another form. Write it as `server.py:N` of `v0.7.0`."


def check(path: Path, tree: ast.Module, _source: str) -> list[tuple[int, str]]:
    docstring = ast.get_docstring(tree, clean=False) or ""
    if not path.is_relative_to(FEATURES) or "v0.7.0" not in docstring:
        return []
    left = THE_FORM.sub("", docstring)
    first = tree.body[0].lineno
    lines = {first + left[: c.start()].count("\n") for c in LEFT_OVER.finditer(left)}
    return [(line, MESSAGE) for line in sorted(lines)]
