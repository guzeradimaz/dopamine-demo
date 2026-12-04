"""Клиент: меню, ответы на вопросы, подбор процедуры, вопрос администратору."""
from __future__ import annotations

from aiogram import Bot, F, Router
from aiogram.filters import Command, CommandStart, StateFilter
from aiogram.fsm.context import FSMContext
from aiogram.types import CallbackQuery, Message

from .. import ai, engine, ops, texts
from .. import keyboards as kb
from ..config import Config
from ..db import Repo
from ..states import Client

router = Router(name="client")


def _seen(repo: Repo, u) -> None:
    repo.touch_user(u.id, ops.user_name(u), u.username)


async def _menu(bot: Bot, cfg: Config, repo: Repo, uid: int, first: bool = False) -> None:
    await ops.send(bot, repo, uid, texts.greeting(cfg) if first else texts.menu(), kb.main_menu(cfg))


@router.message(CommandStart())
async def start(m: Message, bot: Bot, cfg: Config, repo: Repo, state: FSMContext):
    await state.clear()
    _seen(repo, m.from_user)
    repo.log(m.from_user.id, "client", "/start")
    await _menu(bot, cfg, repo, m.from_user.id, first=True)


@router.message(Command("menu"))
async def menu_cmd(m: Message, bot: Bot, cfg: Config, repo: Repo, state: FSMContext):
    await state.clear()
    _seen(repo, m.from_user)
    await _menu(bot, cfg, repo, m.from_user.id)


@router.message(Command("price"))
async def price_cmd(m: Message, bot: Bot, cfg: Config, repo: Repo):
    _seen(repo, m.from_user)
    await ops.send(bot, repo, m.from_user.id, texts.price_list(cfg), kb.answer_kb(engine.booking_url(cfg)))


@router.callback_query(F.data == "m")
async def menu_cb(c: CallbackQuery, bot: Bot, cfg: Config, repo: Repo, state: FSMContext):
    await state.clear()
    await c.answer()
    await _menu(bot, cfg, repo, c.from_user.id)


@router.callback_query(F.data == "pr")
async def price_cb(c: CallbackQuery, bot: Bot, cfg: Config, repo: Repo):
    await c.answer()
    await ops.send(bot, repo, c.from_user.id, texts.price_list(cfg), kb.answer_kb(engine.booking_url(cfg)))


@router.callback_query(F.data == "faq")
async def faq_cb(c: CallbackQuery, bot: Bot, cfg: Config, repo: Repo):
    await c.answer()
    await ops.send(bot, repo, c.from_user.id, "<b>Частые вопросы</b>", kb.faq_menu(cfg))


@router.callback_query(F.data.startswith("f:"))
async def faq_item(c: CallbackQuery, bot: Bot, cfg: Config, repo: Repo):
    fid = c.data[2:]
    await c.answer()
    if fid not in cfg.faq_items:
        return
    markup = kb.address_kb(cfg) if fid == "address" else kb.answer_kb(engine.booking_url(cfg))
    await ops.send(bot, repo, c.from_user.id, texts.faq_answer(cfg, fid), markup)


# --- подбор процедуры: зона -> цель -> бюджет ---
@router.callback_query(F.data.startswith("pk"))
async def picker(c: CallbackQuery, bot: Bot, cfg: Config, repo: Repo):
    await c.answer()
    parts = c.data.split(":")[1:]
    uid = c.from_user.id
    if len(parts) < 3:
        await ops.send(bot, repo, uid, texts.picker_q(len(parts)), kb.picker_kb(cfg, len(parts), c.data))
        return
    zone, goal, budget = parts
    ids, ok = engine.pick(cfg, zone, goal, budget)
    url = engine.booking_url(cfg, ids[0] if len(ids) == 1 else None)
    await ops.send(bot, repo, uid, texts.picker_result(cfg, ids, ok), kb.answer_kb(url))


async def start_picker(bot: Bot, cfg: Config, repo: Repo, uid: int) -> None:
    await ops.send(bot, repo, uid, texts.picker_q(0), kb.picker_kb(cfg, 0, "pk"))


# --- вопрос администратору ---
@router.callback_query(F.data == "ho")
async def ask_admin(c: CallbackQuery, bot: Bot, repo: Repo, state: FSMContext):
    await c.answer()
    await state.set_state(Client.ask_admin)
    await ops.send(bot, repo, c.from_user.id, "Напишите вопрос одним сообщением - передам администратору.")


@router.callback_query(F.data == "hq")
async def handoff_last(c: CallbackQuery, bot: Bot, cfg: Config, repo: Repo):
    await c.answer()
    last = next((t for r, t in reversed(repo.history(c.from_user.id, 20)) if r == "client" and not t.startswith("/")),
                "(вопрос в истории диалога)")
    await ops.handoff(bot, cfg, repo, c.from_user, last, "human")


@router.message(StateFilter(Client.ask_admin), F.text)
async def ask_admin_text(m: Message, bot: Bot, cfg: Config, repo: Repo, state: FSMContext):
    await state.clear()
    _seen(repo, m.from_user)
    repo.log(m.from_user.id, "client", m.text)
    await ops.handoff(bot, cfg, repo, m.from_user, m.text, "human")


# --- свободный текст ---
async def respond(bot: Bot, cfg: Config, repo: Repo, user, text: str, ai_client=None) -> engine.Result:
    res = engine.analyze(cfg, text)
    if res.kind == "unknown":
        res = await ai.classify(cfg, text, ai_client) or res
    uid = user.id
    if res.kind == "handoff":
        await ops.handoff(bot, cfg, repo, user, text, res.reason)
    elif res.kind == "picker":
        await start_picker(bot, cfg, repo, uid)
    elif res.kind == "greeting":
        await _menu(bot, cfg, repo, uid, first=True)
    elif res.kind == "answer":
        markup = kb.address_kb(cfg) if res.faq == ["address"] and not res.services else \
            kb.answer_kb(engine.result_booking_url(cfg, res), admin=True)
        await ops.send(bot, repo, uid, texts.answer(cfg, res), markup)
    else:
        await ops.send(bot, repo, uid, texts.unknown(), kb.unknown_kb(cfg))
    return res


@router.message(F.text & ~F.text.startswith("/"))
async def free_text(m: Message, bot: Bot, cfg: Config, repo: Repo, ai_client=None):
    _seen(repo, m.from_user)
    repo.log(m.from_user.id, "client", m.text)
    await respond(bot, cfg, repo, m.from_user, m.text, ai_client)
