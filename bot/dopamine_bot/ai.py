"""Необязательный помощник на Claude: свободный вопрос -> пункты FAQ / процедуры из прайса.

ИИ здесь только классифицирует. Текст клиенту всегда собирается из faq.json и config.json,
поэтому модель не может «посоветовать» ничего от себя. Медицинские вопросы отсекаются
ещё до вызова (handoff.risky_keys) и запрещены в системном промпте.

  * ANTHROPIC_API_KEY задан -> официальный SDK `anthropic` (модель из config.json, по умолчанию claude-sonnet-5);
  * ключа нет или любая ошибка API -> None, бот показывает меню кнопок.
"""
from __future__ import annotations

import json
import logging
import re

from .config import Config
from .engine import Result

log = logging.getLogger(__name__)

SYSTEM_PROMPT = """Ты сортируешь вопросы клиентов студии косметологии и массажа по готовым ответам.
Ты НЕ отвечаешь клиенту сам. Ты только выбираешь подходящие id из списков ниже.

Правила:
- Не давай медицинских рекомендаций, диагнозов, советов по лечению, препаратам и противопоказаниям для конкретного человека.
- Если вопрос про здоровье, беременность, кормление, лекарства, болезни или состояние кожи конкретного человека,
  про боль или реакцию после процедуры - ставь "handoff": true.
- Если клиент просит человека, жалуется или вопрос не подходит ни к одному id - "handoff": true.
- Выбирай не больше 2 id FAQ и не больше 3 id процедур. Только id из списков, ничего не придумывай.

Верни ровно JSON без пояснений: {"faq_ids": [], "service_ids": [], "handoff": false}"""


def catalog(cfg: Config) -> str:
    faq = "\n".join(f"- {it['id']}: {it['title']}" for it in cfg.faq["items"])
    svc = "\n".join(f"- {s.id}: {s.name}" for s in cfg.services.values())
    return f"FAQ:\n{faq}\n\nПроцедуры:\n{svc}"


def make_client(cfg: Config):
    """AsyncAnthropic-клиент или None, если ключа нет."""
    if not cfg.anthropic_key:
        return None
    from anthropic import AsyncAnthropic

    return AsyncAnthropic(api_key=cfg.anthropic_key)


def parse(cfg: Config, raw: str) -> Result | None:
    m = re.search(r"\{.*\}", raw, re.S)
    data = json.loads(m.group(0) if m else raw)
    if data.get("handoff"):
        return Result("handoff", reason="ai")
    items = cfg.faq_items
    faq = [f for f in data.get("faq_ids", []) if f in items][:2]
    services = [s for s in data.get("service_ids", []) if s in cfg.services][:3]
    if not faq and not services:
        return None
    return Result("answer", services=services, faq=faq)


async def classify(cfg: Config, text: str, client) -> Result | None:
    """Result или None (тогда бот показывает меню). Исключения не выпускает."""
    if client is None:
        return None
    try:
        resp = await client.messages.create(
            model=cfg.ai_model,
            max_tokens=cfg.ai_max_tokens,
            system=SYSTEM_PROMPT + "\n\n" + catalog(cfg),
            messages=[{"role": "user", "content": f"Вопрос клиента:\n<question>\n{text.strip()[:1000]}\n</question>"}],
        )
        if resp.stop_reason == "refusal":
            return Result("handoff", reason="ai")
        out = "".join(getattr(b, "text", "") for b in resp.content if getattr(b, "type", "") == "text")
        return parse(cfg, out)
    except Exception:  # noqa: BLE001 - любая ошибка API -> меню кнопок, клиент не остаётся без ответа
        log.exception("AI classify failed, falling back to menu")
        return None
