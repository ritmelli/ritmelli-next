import json
import subprocess
from pathlib import Path

WORKFLOWS = Path(__file__).resolve().parent.parent / ".claude" / "workflows"
COMPILE = """
const AsyncFunction = (async () => {}).constructor
for (const file of process.argv.slice(1)) {
  const body = require('fs').readFileSync(file, 'utf8')
  new AsyncFunction(body.replace('export const meta', 'const meta'))
}
"""
RUN = """
const AsyncFunction = (async () => {}).constructor
const body = require('fs').readFileSync(process.argv[1], 'utf8')
const run = new AsyncFunction('args', 'phase', 'agent', 'parallel', body.replace('export const meta', 'const meta'))
const agent = async (_, options) => console.log(options.label)
run(JSON.parse(process.argv[2]), () => {}, agent, async () => []).catch(error => console.log(error.message))
"""


def compiled(files: list[Path]) -> subprocess.CompletedProcess[str]:
    node = ["node", "-e", COMPILE, *map(str, files)]
    return subprocess.run(node, capture_output=True, encoding="utf-8")


def test_each_workflow_compiles_as_the_body_of_an_async_function() -> None:
    files = sorted(WORKFLOWS.glob("*.js"))
    assert files
    result = compiled(files)
    assert result.returncode == 0, result.stderr


def test_a_workflow_one_brace_short_fails(tmp_path: Path) -> None:
    broken = tmp_path / "broken.js"
    broken.write_text("export const meta = {}\nif (args) {\n  log(1)\n", "utf-8")
    result = compiled([broken])
    assert result.returncode == 1


def test_stage_plan_without_out_stops_before_any_agent() -> None:
    args = json.dumps({"front": "f", "title": "t", "scope": "s"})
    node = ["node", "-e", RUN, str(WORKFLOWS / "stage-plan.js"), args]
    result = subprocess.run(node, capture_output=True, encoding="utf-8")
    assert result.stdout == "stage-plan: args lacks out\n"
