"""Администратор: ответ клиенту из бота, «процедура проведена» -> напоминание через N дней."""
from __future__ import annotations

from html import escape

from aiogram import Bot, F, Router
from aiogram.filters import BaseFilter, Command, StateFilter
from aiogram.fsm.context import FSMContext
from aiogram.types import CallbackQuery, Message, TelegramObject

from .. import engine, ops, texts
from .. import keyboards as kb
from ..config import Config
from ..db import Repo
from ..states import Admin

router = Router(name="admin")


class IsAdmin(BaseFilter):
    async def __call__(self, event: TelegramObject, cfg: Config) -> bool:
        u = getattr(event, "from_user", None)
        return bool(u and cfg.is_admin(u.id))


router.message.filter(IsAdmin())
router.callback_query.filter(IsAdmin())


def _name(repo: Repo, uid: int) -> str:
    u = repo.user(uid)
    return (u["name"] if u else "") or str(uid)


@router.message(Command("admin"))
async def admin_home(m: Message, repo: Repo):
    n = len(repo.open_handoffs())
    await m.answer(f"🧑‍💼 <b>Админ-режим</b>\nОткрытых вопросов: <b>{n}</b>\n"
                   "/clients - последние клиенты (ответить, отметить процедуру)")


@router.message(Command("clients"))
async def clients(m: Message, repo: Repo):
    rows = repo.recent_clients()
    if not rows:
        await m.answer("Пока никто не писал.")
        return
    await m.answer("<b>Последние клиенты</b>", reply_markup=kb.clients_kb(rows))


@router.callback_query(F.data.startswith("cl:"))
async def client_card(c: CallbackQuery, cfg: Config, repo: Repo):
    uid = int(c.data[3:])
    await c.answer()
    hist = repo.history(uid, cfg.handoff["history_messages"])
    role = {"client": "👤", "bot": "🤖", "admin": "🧑‍💼"}
    body = "\n".join(f"{role.get(r, '•')} {escape(t[:200])}" for r, t in hist) or "Сообщений нет."
    await c.message.answer(f"<b>{escape(_name(repo, uid))}</b>\n{body}", reply_markup=kb.client_admin_kb(uid))


@router.callback_query(F.data.startswith("ar:"))
async def reply_start(c: CallbackQuery, repo: Repo, state: FSMContext):
    uid = int(c.data[3:])
    await c.answer()
    await state.set_state(Admin.reply)
    await state.update_data(uid=uid)
    await c.message.answer(f"Напишите ответ для <b>{escape(_name(repo, uid))}</b> одним сообщением. /cancel - отмена.")


@router.message(StateFilter(Admin.reply), Command("cancel"))
async def reply_cancel(m: Message, state: FSMContext):
    await state.clear()
    await m.answer("Отменено.")


@router.message(StateFilter(Admin.reply), F.text)
async def reply_send(m: Message, bot: Bot, cfg: Config, repo: Repo, state: FSMContext):
    uid = (await state.get_data())["uid"]
    await state.clear()
    await ops.send(bot, repo, uid, texts.admin_reply_to_client(m.text), kb.answer_kb(engine.booking_url(cfg)), role="admin")
    for h in repo.open_handoffs():
        if h["user_id"] == uid:
            repo.set_handoff(h["id"], "answered")
    await m.answer(f"✅ Отправлено: {escape(_name(repo, uid))}", reply_markup=kb.client_admin_kb(uid))


@router.callback_query(F.data.startswith("ad:"))
async def done_pick(c: CallbackQuery, cfg: Config, repo: Repo):
    uid = int(c.data[3:])
    await c.answer()
    await c.message.answer(f"Какая процедура проведена у <b>{escape(_name(repo, uid))}</b>?\n"
                           "<i>Интервалы курса примерные (демо), меняются в config.json.</i>",
                           reply_markup=kb.done_services_kb(cfg, uid))


@router.callback_query(F.data.startswith("dv:"))
async def done_mark(c: CallbackQuery, cfg: Config, repo: Repo):
    _, uid, sid = c.data.split(":", 2)
    if sid not in cfg.services:
        await c.answer("Нет такой процедуры", show_alert=True)
        return
    v = repo.mark_done(int(uid), sid)
    await c.answer("Отмечено")
    s = cfg.services[sid]
    await c.message.answer(f"✅ {escape(s.name)} - проведена.\n"
                           f"Напомню {escape(_name(repo, int(uid)))} о следующей процедуре "
                           f"<b>{v.remind_at:%d.%m}</b> (через {s.repeat_days} дн.).")


@router.callback_query(F.data.startswith("hc:"))
async def handoff_close(c: CallbackQuery, repo: Repo):
    repo.set_handoff(int(c.data[3:]), "closed")
    await c.answer("Вопрос закрыт")


@router.callback_query(F.data == "ax")
async def cancel_cb(c: CallbackQuery):
    await c.answer("Отменено")


