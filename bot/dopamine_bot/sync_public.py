"""Собирает public/data/data.js (эмуляторы) и блок цен в public/site/index.html из config.json и faq.json.

  python -m dopamine_bot.sync_public
"""
from __future__ import annotations

import json
import re
from html import escape

from .config import BOT_DIR, DEFAULT_CONFIG, DEFAULT_FAQ
from .texts import dur

TARGET = BOT_DIR.parent / "public" / "data" / "data.js"
SITE = BOT_DIR.parent / "public" / "site" / "index.html"
BEGIN = "<!-- PRICES:BEGIN (генерируется из bot/config.json: python -m dopamine_bot.sync_public) -->"
END = "<!-- PRICES:END -->"


def render() -> str:
    cfg = json.loads(DEFAULT_CONFIG.read_text(encoding="utf-8"))
    faq = json.loads(DEFAULT_FAQ.read_text(encoding="utf-8"))
    body = json.dumps({"config": cfg, "faq": faq}, ensure_ascii=False, indent=1)
    return ("/* Сгенерировано из bot/config.json и bot/faq.json: python -m dopamine_bot.sync_public. Не править руками. */\n"
            f"window.DOPA = {body};\n")


def render_prices() -> str:
    cfg = json.loads(DEFAULT_CONFIG.read_text(encoding="utf-8"))
    out = [BEGIN, '    <div class="cats">']
    for c in cfg["categories"]:
        out.append(f'      <div class="cat"><h3>{escape(c["name"])}</h3><ul>')
        for sv in cfg["services"]:
            if sv["category"] == c["id"]:
                out.append(f'        <li><span>{escape(sv["name"])}<small>~{dur(sv["duration"])}</small></span>'
                           f'<b>от {sv["price_from"]} BYN</b></li>')
        out.append("      </ul></div>")
    out += ["    </div>", f'    <p class="note">{escape(cfg["price_note"])}</p>', "    " + END]
    return "\n".join(out)


def render_site(html: str) -> str:
    return re.sub(re.escape(BEGIN) + ".*?" + re.escape(END), lambda _m: render_prices(), html, flags=re.S)


def main() -> None:
    TARGET.parent.mkdir(parents=True, exist_ok=True)
    TARGET.write_text(render(), encoding="utf-8")
    SITE.write_text(render_site(SITE.read_text(encoding="utf-8")), encoding="utf-8")
    print(f"written -> {TARGET}, {SITE}")


if __name__ == "__main__":
    main()
