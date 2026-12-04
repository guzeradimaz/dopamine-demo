"""public/shared/engine.js (эмуляторы бота и директа) разбирает вопросы так же, как бот."""
import json
import shutil
import subprocess

import pytest

from dopamine_bot import engine

from .conftest import BOT

ENGINE = BOT.parent / "public" / "shared" / "engine.js"
pytestmark = pytest.mark.skipif(not shutil.which("node"), reason="node не установлен")

QUESTIONS = [
    "Сколько стоит чистка и есть ли окна в субботу?", "ультразвуковая чистка", "цена массажа спины", "сколько стоит массаж",
    "пилинг тела", "пилинг лица", "где вы находитесь", "какие противопоказания", "прайс", "что мне подойдёт",
    "добрый день", "я беременна можно чистку", "позовите администратора", "абырвалг", "как часто делать курс",
    "сколько длится обёртывание", "есть окошко на завтра?", "телефон", "альгинатная маска и увлажнение",
]


def node(expr: str):
    js = (f"const E=require({json.dumps(str(ENGINE))});"
          f"const D={{config:require({json.dumps(str(BOT / 'config.json'))}),faq:require({json.dumps(str(BOT / 'faq.json'))})}};"
          f"console.log(JSON.stringify({expr}))")
    return json.loads(subprocess.run(["node", "-e", js], capture_output=True, text=True, check=True).stdout)


def test_analyze_matches(cfg):
    js = node(f"{json.dumps(QUESTIONS, ensure_ascii=False)}.map(q=>E.analyze(D,q))")
    py = [engine.analyze(cfg, q).as_dict() for q in QUESTIONS]
    assert js == py


def test_picker_matches(cfg):
    combos = [(z["id"], g["id"], b["id"]) for z in cfg.picker["zones"] for g in cfg.picker["goals"] for b in cfg.picker["budgets"]]
    js = node(f"{json.dumps(combos)}.map(([z,g,b])=>{{const r=E.pick(D,z,g,b);return [r.ids,r.inBudget]}})")
    py = [list(engine.pick(cfg, *c)) for c in combos]
    assert js == py


def test_booking_url_matches(cfg):
    assert node("E.bookingUrl(D,'clean_us')") == engine.booking_url(cfg, "clean_us")
