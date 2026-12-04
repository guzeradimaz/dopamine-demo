"""Правила без ИИ: разбор вопроса клиента, подбор процедуры, ссылка на запись в YClients.

Та же логика продублирована в public/shared/engine.js (веб-эмуляторы бота и директа);
tests/test_js_engine.py сверяет обе реализации на одних и тех же фразах.
"""
from __future__ import annotations

import re
from dataclasses import dataclass, field

from .config import Config, Service

MAX_SERVICES = 3
MAX_FAQ = 2


def norm(text: str) -> str:
    t = (text or "").lower().replace("ё", "е")
    t = re.sub(r"[^\w\s]", " ", t)
    return " " + re.sub(r"\s+", " ", t).strip() + " "


def _has(t: str, keys: list[str]) -> bool:
    return any(k in t for k in keys)


@dataclass
class Result:
    kind: str  # answer | picker | greeting | handoff | unknown
    services: list[str] = field(default_factory=list)
    faq: list[str] = field(default_factory=list)
    price_list: bool = False
    reason: str = ""  # для handoff: risky | human

    def as_dict(self) -> dict:
        return {"kind": self.kind, "services": self.services, "faq": self.faq,
                "price_list": self.price_list, "reason": self.reason}


def match_services(cfg: Config, t: str) -> list[str]:
    """Процедуры, упомянутые в тексте. Ключ, общий для нескольких процедур (``чистк``, ``массаж``),
    выдаёт их все, но если есть уточнение (``ультразвук``, ``массаж спин``) - остаётся только уточнённая."""
    owners: dict[str, int] = {}
    for s in cfg.services.values():
        for k in s.keys:
            owners[k] = owners.get(k, 0) + 1
    hits: dict[str, list[str]] = {}
    for s in cfg.services.values():
        ks = [k for k in s.keys if k in t]
        if ks:
            hits[s.id] = ks
    if not hits:
        return []
    unique = {sid for sid, ks in hits.items() if any(owners[k] == 1 for k in ks)}
    if unique:
        hits = {sid: ks for sid, ks in hits.items() if sid in unique}
    # «пилинг» внутри «пилинг тел» - остаётся более точное совпадение
    all_keys = [k for ks in hits.values() for k in ks]
    keep = [sid for sid, ks in hits.items()
            if not all(any(k != o and k in o for o in all_keys) for k in ks)]
    return keep[:MAX_SERVICES]


def analyze(cfg: Config, text: str) -> Result:
    t = norm(text)
    h, f = cfg.handoff, cfg.faq
    if _has(t, h["risky_keys"]):
        return Result("handoff", reason="risky")
    if _has(t, h["human_keys"]):
        return Result("handoff", reason="human")
    services = match_services(cfg, t)
    faq = [it["id"] for it in f["items"] if _has(t, it["keys"])][:MAX_FAQ]
    price = _has(t, f["price_keys"])
    duration = _has(t, f["duration_keys"])
    if _has(t, f["picker_keys"]) and not services:
        return Result("picker", faq=faq)
    if services or faq:
        return Result("answer", services=services, faq=faq)
    if price or duration:
        return Result("answer", price_list=True)
    if _has(t, f["greeting_keys"]):
        return Result("greeting")
    return Result("unknown")


def pick(cfg: Config, zone: str, goal: str, budget: str) -> tuple[list[str], bool]:
    """1-2 процедуры из прайса под зону, цель и бюджет. Второй элемент - попали ли в бюджет."""
    b = next(x for x in cfg.picker["budgets"] if x["id"] == budget)
    pool = sorted((s for s in cfg.services.values() if s.zone == zone and s.goal == goal),
                  key=lambda s: (s.price_from, s.id))
    fit = [s for s in pool if b["min"] <= s.price_from <= b["max"]]
    if fit:
        return [s.id for s in fit[:2]], True
    # в бюджет не попали: ближайшая по цене
    near = sorted(pool, key=lambda s: (min(abs(s.price_from - b["min"]), abs(s.price_from - b["max"])), s.price_from))
    return [s.id for s in near[:1]], False


def booking_url(cfg: Config, service: Service | str | None = None) -> str:
    """Ссылка на запись в YClients: на услугу, если задан шаблон и id, иначе общая страница."""
    if isinstance(service, str):
        service = cfg.services.get(service)
    tpl = cfg.booking.get("service_url_template") or ""
    if service is not None and service.yclients_id and "{id}" in tpl:
        return tpl.replace("{id}", str(service.yclients_id))
    return cfg.booking["url"]


def result_booking_url(cfg: Config, res: Result) -> str:
    return booking_url(cfg, res.services[0] if len(res.services) == 1 else None)
