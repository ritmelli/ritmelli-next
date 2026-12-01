import subprocess
from pathlib import Path

import pytest

WORKFLOWS = Path(__file__).resolve().parent.parent / ".claude" / "workflows"
COMPILE = """
const AsyncFunction = (async () => {}).constructor
for (const file of process.argv.slice(1)) {
  const body = require('fs').readFileSync(file, 'utf8')
  new AsyncFunction(body.replace('export const meta', 'const meta'))
}
"""
ROUND_WITH_A_SILENT_AUTHOR = """
const AsyncFunction = (async () => {}).constructor
const body = require('fs').readFileSync(process.argv[1], 'utf8')
const reviewed = { in_dir: true, head: 'a'.repeat(40), findings: [], patterns: [] }
const agent = async (_, { agentType }) => agentType === 'reviewer' ? reviewed : null
new AsyncFunction('args', 'agent', 'phase', body.replace('export const meta', 'const meta'))({ n: 2, pr: 7 }, agent, () => {})
  .then(round => console.log(JSON.stringify(round)), error => console.log(error.message))
"""


def compiled(files: list[Path]) -> subprocess.CompletedProcess[str]:
    node = ["node", "-e", COMPILE, *map(str, files)]
    return subprocess.run(node, capture_output=True, encoding="utf-8")


@pytest.mark.timeout(5)
def test_each_workflow_compiles_as_the_body_of_an_async_function() -> None:
    files = sorted(WORKFLOWS.glob("*.js"))
    assert files
    result = compiled(files)
    assert result.returncode == 0, result.stderr


@pytest.mark.timeout(5)
def test_a_workflow_one_brace_short_fails(tmp_path: Path) -> None:
    broken = tmp_path / "broken.js"
    broken.write_text("export const meta = {}\nif (args) {\n  log(1)\n", "utf-8")
    result = compiled([broken])
    assert result.returncode == 1


@pytest.mark.timeout(5)
def test_a_round_whose_author_returns_nothing_stops_with_its_number() -> None:
    node = ["node", "-e", ROUND_WITH_A_SILENT_AUTHOR, str(WORKFLOWS / "pr-round.js")]
    result = subprocess.run(node, capture_output=True, encoding="utf-8")
    assert result.stdout == "review round 2 of #7: the author returned nothing\n"
