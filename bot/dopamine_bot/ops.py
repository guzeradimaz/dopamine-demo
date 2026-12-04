"""Действия, общие для обработчиков: отправка с записью в историю, передача администратору, напоминания."""
from __future__ import annotations

import logging
import re

from aiogram import Bot
from aiogram.types import InlineKeyboardMarkup, User

from . import keyboards as kb
from . import texts
from .config import Config
from .db import Repo
from .engine import booking_url

log = logging.getLogger(__name__)


def plain(html: str) -> str:
    return re.sub(r"<[^>]+>", "", html)


def user_name(u: User) -> str:
    return " ".join(x for x in (u.first_name, u.last_name) if x) or str(u.id)


async def send(bot: Bot, repo: Repo, uid: int, html: str, markup: InlineKeyboardMarkup | None = None,
               role: str = "bot") -> None:
    await bot.send_message(uid, html, reply_markup=markup)
    repo.log(uid, role, plain(html))


async def handoff(bot: Bot, cfg: Config, repo: Repo, user: User, question: str, reason: str) -> int:
    """Клиенту - «передаю администратору», каждому админу - вопрос с историей диалога и кнопками."""
    hid = repo.open_handoff(user.id, question)
    await send(bot, repo, user.id, texts.handoff_client(reason), kb.answer_kb(booking_url(cfg)))
    hist = repo.history(user.id, cfg.handoff["history_messages"])
    card = texts.handoff_admin(user_name(user), user.username, question, hist)
    if not cfg.admin_ids:
        log.warning("handoff #%s: ADMIN_IDS пуст, вопрос никому не отправлен", hid)
    for aid in cfg.admin_ids:
        try:
            await bot.send_message(aid, card, reply_markup=kb.handoff_admin_kb(user.id, hid))
        except Exception:  # noqa: BLE001 - один недоступный админ не должен ронять остальных
            log.exception("cannot notify admin %s", aid)
    return hid


async def send_reminders(bot: Bot, cfg: Config, repo: Repo, user_id: int | None = None, force: bool = False) -> int:
    """Отправить напоминания о следующей процедуре курса, у которых подошёл срок (или все - force)."""
    visits = repo.pending_visits(user_id) if force and user_id is not None else repo.due_visits(cfg.now(), user_id)
    n = 0
    for v in visits:
        s = cfg.services[v.service_id]
        try:
            await send(bot, repo, v.user_id, texts.reminder(cfg, s), kb.answer_kb(booking_url(cfg, s)))
        except Exception:  # noqa: BLE001 - клиент заблокировал бота и т.п.
            log.exception("reminder %s failed", v.id)
        repo.mark_sent(v.id)
        n += 1
    return n
