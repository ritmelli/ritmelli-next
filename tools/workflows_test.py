import subprocess
from pathlib import Path

WORKFLOWS = Path(__file__).resolve().parent.parent / ".claude" / "workflows"
COMPILE = """
const AsyncFunction = (async () => {}).constructor
for (const file of process.argv.slice(1)) {
  console.error(file)
  const body = require('fs').readFileSync(file, 'utf8')
  new AsyncFunction(body.replace('export const meta', 'const meta'))
}
"""


def compiled(files: list[Path]) -> subprocess.CompletedProcess[str]:
    node = ["node", "-e", COMPILE, *map(str, files)]
    return subprocess.run(node, capture_output=True, encoding="utf-8", check=False)


def test_each_workflow_compiles_as_the_body_of_an_async_function() -> None:
    files = sorted(WORKFLOWS.glob("*.js"))
    assert files
    result = compiled(files)
    assert result.returncode == 0, result.stderr


def test_a_workflow_one_brace_short_fails_and_names_its_file(tmp_path: Path) -> None:
    broken = tmp_path / "broken.js"
    broken.write_text("export const meta = {}\nif (args) {\n  log(1)\n", "utf-8")
    result = compiled([broken])
    assert (result.returncode, result.stderr.splitlines()[0]) == (1, str(broken))
