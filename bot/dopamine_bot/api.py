"""Мини-HTTP API (aiohttp, порт 8819): здоровье и тот же разбор вопроса, что в боте.

Задел под Instagram: обработчик вебхука Instagram Messaging API (Meta) зовёт /api/answer
(или напрямую engine.analyze) и отправляет ответ через Graph API. См. README.
"""
from __future__ import annotations

from aiohttp import web

from . import ai, engine, ops, texts
from .config import Config


def create_app(cfg: Config, ai_client=None) -> web.Application:
    app = web.Application()

    async def health(_req):
        return web.json_response({"ok": True, "services": len(cfg.services), "faq": len(cfg.faq["items"])})

    async def answer(req: web.Request):
        try:
            data = await req.json()
        except Exception:  # noqa: BLE001
            return web.json_response({"error": "json body expected"}, status=400)
        text = str(data.get("text", ""))[:1000]
        if not text.strip():
            return web.json_response({"error": "text is empty"}, status=400)
        res = engine.analyze(cfg, text)
        if res.kind == "unknown":
            res = await ai.classify(cfg, text, ai_client) or res
        reply = {
            "answer": texts.answer(cfg, res),
            "handoff": texts.handoff_client(res.reason),
            "picker": texts.picker_q(0),
            "greeting": texts.greeting(cfg),
            "unknown": texts.unknown(),
        }[res.kind]
        return web.json_response({**res.as_dict(), "text": ops.plain(reply),
                                  "booking_url": engine.result_booking_url(cfg, res)})

    app.router.add_get("/api/health", health)
    app.router.add_post("/api/answer", answer)
    return app
