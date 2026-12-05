import ast
from pathlib import Path

import no_reply_skips_what_a_refusal_does as rule
import pytest

REJECTING = """\
/** @import { Commands, Message } from "./contract.js" */

/**
 * @typedef {{ok: true, rev: number, data: unknown} | {ok: false, rev: number, error: Message}} Reply
 */

/**
 * @template {keyof Commands} Name
 * @param {Name} name
 * @param {Commands[Name]["args"]} args
 * @returns {Promise<Reply>}
 */
export async function send(name, args) {
  const response = await fetch(`/api/command/${name}`, {
    method: "POST",
    headers: { "Content-Type": "application/json" },
    body: JSON.stringify(args),
  });
  return response.json();
}
"""
CASES = {
    "#788": (
        "ui/src/pieces/welcome/piece.js",
        76,
        """\
  dialog.addEventListener("close", async () => {
    const reply = await send("dismiss_welcome", {});
    if (!reply.ok) notice(reply.error);
  });
""",
    ),
    "#1015": (
        "ui/src/pieces/next_deck/piece.js",
        118,
        """\
  play.addEventListener("click", () => send("skip", {}).then(told));
  remove.addEventListener("click", () => send("remove", { qid }).then(told));
""",
    ),
}
REFUSING = """\
export async function send(name, args) {
  try {
    const response = await fetch(`/api/command/${name}`, { method: "POST" });
    return await response.json();
  } catch {
    return { ok: false, rev: -1, error: { key: NO_REPLY, params: {}, text: "" } };
  }
}
"""
TEXTS_LOAD = (
    "const reply = await fetch(new URL(`../texts/${lang}.json`, import.meta.url));\n"
)
TRIED = """\
try {
  if (ready) {
    wait();
  }
  fetch(now);
} catch {
  fetch(late);
}
fetch(again);
try {
  done();
} catch {}
"""
DECK = "ui/src/pieces/deck/piece.js"


def flagged(path: str, first: int, source: str) -> list[tuple[int, str]]:
    return rule.check(Path(path), ast.parse(""), "\n" * (first - 1) + source)


@pytest.mark.parametrize("pr", CASES)
def test_it_flags_the_fetch_each_occurrence_waited_on_and_not_the_piece(
    pr: str,
) -> None:
    path, first, piece = CASES[pr]
    sent = flagged(rule.SENDER, 1, REJECTING)
    assert (sent, flagged(path, first, piece)) == ([(14, rule.UNCAUGHT)], [])


def test_a_piece_that_fetches_by_itself_is_flagged_even_in_a_try() -> None:
    own = 'next.addEventListener("click", () => fetch("/api/command/skip"));\n'
    tried = "try {\n  await fetch(`/api/command/${name}`);\n} catch {}\n"
    assert flagged(DECK, 175, own) == [(175, rule.ELSEWHERE)]
    assert flagged(DECK, 1, tried) == [(2, rule.ELSEWHERE)]


def test_a_refusing_send_and_the_texts_pass_and_a_fetch_past_a_try_does_not() -> None:
    assert flagged(rule.SENDER, 1, REFUSING) == []
    assert flagged(rule.TEXTS, 9, TEXTS_LOAD) == []
    assert [line for line, _ in flagged(rule.SENDER, 1, TRIED)] == [7, 9]


def test_it_reads_send_js_and_each_piece_and_no_script_outside_src(
    tmp_path: Path,
) -> None:
    for path in (rule.SENDER, DECK, "ui/eslint.config.js"):
        (tmp_path / path).parent.mkdir(parents=True, exist_ok=True)
        (tmp_path / path).touch()
    read = sorted(p.relative_to(tmp_path).as_posix() for p in tmp_path.glob(rule.FILES))
    assert read == [DECK, rule.SENDER]
