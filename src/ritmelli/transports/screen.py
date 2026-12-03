import sys
import tomllib
from functools import cache, partial
from pathlib import Path
from typing import Any

from aiohttp import web

from ritmelli.features.voice.ops.effects import effects

PAGE = "/t/ritmelli/"


def ui_folder() -> Path:
    if getattr(sys, "frozen", False):
        return Path(sys.executable).parent / "_internal" / "ui"
    return Path(__file__).parents[3] / "ui"


def texts(contract: dict[str, Any], ui: Path, lang: str, /) -> dict[str, str]:
    files = (ui / "src").glob("**/texts.toml")
    tables = [tomllib.loads(path.read_text("utf-8")) for path in files]
    named = {
        f"effect.{each.id}.name": {"pt": each.name_pt, "en": each.name_en}
        for each in effects()
    }
    described = {
        f"effect.{each.id}.desc": {"pt": each.desc_pt, "en": each.desc_en}
        for each in effects()
    }
    return {
        key: text[lang]
        for table in [contract["messages"], named, described, *tables]
        for key, text in table.items()
    }


async def _home(_: web.Request) -> web.Response:
    raise web.HTTPFound(PAGE)


async def unstored(request: web.Request, response: web.StreamResponse) -> None:
    if request.path.startswith(PAGE):
        response.headers["Cache-Control"] = "no-cache"


def routes(contract: dict[str, Any], /) -> list[web.AbstractRouteDef]:
    ui = ui_folder()
    worded = cache(partial(texts, contract, ui))

    async def page(_: web.Request) -> web.FileResponse:
        return web.FileResponse(ui / "index.html")

    async def wording(request: web.Request) -> web.Response:
        return web.json_response(worded(request.match_info["lang"]))

    return [
        web.get("/", _home),
        web.get(PAGE, page),
        web.get(PAGE + "texts/{lang:en|pt}.json", wording),
        web.static(PAGE + "src", ui / "src"),
    ]
