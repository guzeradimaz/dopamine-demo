"""Демо-команды (только DEMO_MODE=1): стать админом, сбросить свои данные, получить напоминание сейчас."""
from __future__ import annotations

from aiogram import Bot, Router
from aiogram.filters import BaseFilter, Command
from aiogram.fsm.context import FSMContext
from aiogram.types import Message, TelegramObject

from .. import ops
from ..config import Config
from ..db import Repo

router = Router(name="demo")


class DemoOnly(BaseFilter):
    async def __call__(self, event: TelegramObject, cfg: Config) -> bool:
        return cfg.demo_mode


router.message.filter(DemoOnly())


@router.message(Command("demo_admin"))
async def demo_admin(m: Message, cfg: Config):
    uid = m.from_user.id
    if uid in cfg.admin_ids:
        cfg.admin_ids.discard(uid)
        await m.answer("Демо: админ-режим выключен. Вы снова клиент.")
    else:
        cfg.admin_ids.add(uid)
        await m.answer("Демо: вы администратор. Вопросы клиентов придут сюда.\n/admin - админ-меню, /clients - клиенты.")


@router.message(Command("demo_reset"))
async def demo_reset(m: Message, repo: Repo, state: FSMContext):
    await state.clear()
    repo.reset_user(m.from_user.id)
    await m.answer("Демо: ваша история, вопросы и напоминания удалены. /start - начать заново.")


@router.message(Command("demo_remind"))
async def demo_remind(m: Message, bot: Bot, cfg: Config, repo: Repo):
    n = await ops.send_reminders(bot, cfg, repo, m.from_user.id, force=True)
    if not n:
        await m.answer("Демо: напоминаний нет. Админ сначала отмечает «Процедура проведена».")
