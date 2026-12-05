import ast
from pathlib import Path

import pytest
import text_key_not_snake_case as rule

ROOT = Path(__file__).resolve().parents[2]
OCCURRENCES = {
    "#782": ("ui/src/pieces/shutdown/texts.toml", 25, "shutdown.offText"),
    "#788": ("ui/src/pieces/welcome/texts.toml", 45, "devices.discordHint"),
    "#792": ("ui/src/pieces/search/texts.toml", 5, "search.promptShort"),
}
NEIGHBOURS = """\
["search.prompt"]
en = "Search YouTube or paste a link"
pt = "Buscar no YouTube ou colar um link"

["offline.off_text"]
en = "The music stopped playing through the microphone, but your voice still reaches the game as usual. To turn Ritmelli back on, open it from the Start menu on the computer."
pt = "A música parou de tocar no microfone, e a sua voz continua normal no jogo. Para ligar o Ritmelli novamente, abra-o pelo menu Iniciar do computador."

["devices.same_mic"]
en = "In Ritmelli, in the game, and in voice calls, choose the same microphone: the one you speak into."
pt = "No Ritmelli, no jogo e nas chamadas de voz, escolha o mesmo microfone: o que você usa para falar."

["effect.voice-changer.name"]
en = "Voice changer"
pt = "Troca de voz"
"""


def flagged(path: str, source: str) -> list[int]:
    assert ROOT / path in ROOT.glob(rule.FILES)
    found = rule.check(Path(path), ast.parse(""), source)
    return [line for line, _ in found]


@pytest.mark.parametrize("pr", OCCURRENCES)
def test_it_flags_each_occurrence(pr: str) -> None:
    path, line, key = OCCURRENCES[pr]
    assert flagged(path, "\n" * (line - 1) + f'["{key}"]\n') == [line]


def test_snake_case_keys_and_effect_ids_pass() -> None:
    assert flagged("ui/src/pieces/offline/texts.toml", NEIGHBOURS) == []
