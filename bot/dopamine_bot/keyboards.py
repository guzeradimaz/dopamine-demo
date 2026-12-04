"""Инлайн-клавиатуры. Под каждым ответом клиенту - «Выбрать время» (ссылка на их YClients)."""
from __future__ import annotations

from aiogram.types import InlineKeyboardButton as Btn
from aiogram.types import InlineKeyboardMarkup as Kb

from .config import Config

BOOK = "🗓 Выбрать время"


def book_btn(url: str) -> Btn:
    return Btn(text=BOOK, url=url)


def main_menu(cfg: Config) -> Kb:
    return Kb(inline_keyboard=[
        [Btn(text="💆‍♀️ Подобрать процедуру", callback_data="pk")],
        [Btn(text="💰 Цены", callback_data="pr"), Btn(text="❓ Частые вопросы", callback_data="faq")],
        [Btn(text="📍 Как добраться", callback_data="f:address"), Btn(text="💬 Администратору", callback_data="ho")],
        [book_btn(cfg.booking["url"])],
    ])


def answer_kb(url: str, *, admin: bool = False) -> Kb:
    rows = [[book_btn(url)]]
    second = [Btn(text="← Меню", callback_data="m")]
    if admin:
        second.append(Btn(text="💬 Администратору", callback_data="ho"))
    rows.append(second)
    return Kb(inline_keyboard=rows)


def address_kb(cfg: Config) -> Kb:
    return Kb(inline_keyboard=[
        [Btn(text="🗺 Яндекс.Карты", url=cfg.business["maps"]["yandex"])],
        [book_btn(cfg.booking["url"])],
        [Btn(text="← Меню", callback_data="m")],
    ])


def faq_menu(cfg: Config) -> Kb:
    rows = [[Btn(text=it["title"], callback_data=f"f:{it['id']}")] for it in cfg.faq["items"]]
    rows.append([Btn(text="← Меню", callback_data="m")])
    return Kb(inline_keyboard=rows)


def unknown_kb(cfg: Config) -> Kb:
    return Kb(inline_keyboard=[
        [Btn(text="💬 Передать администратору", callback_data="hq")],
        [Btn(text="💆‍♀️ Подобрать процедуру", callback_data="pk"), Btn(text="💰 Цены", callback_data="pr")],
        [Btn(text="❓ Частые вопросы", callback_data="faq")],
        [book_btn(cfg.booking["url"])],
    ])


def picker_kb(cfg: Config, step: int, prefix: str) -> Kb:
    p = cfg.picker
    opts = [p["zones"], p["goals"], p["budgets"]][step]
    row = [Btn(text=o["name"], callback_data=f"{prefix}:{o['id']}") for o in opts]
    return Kb(inline_keyboard=[row, [Btn(text="← Меню", callback_data="m")]])


# --- админ ---
def handoff_admin_kb(uid: int, hid: int) -> Kb:
    return Kb(inline_keyboard=[
        [Btn(text="✍️ Ответить", callback_data=f"ar:{uid}")],
        [Btn(text="✅ Процедура проведена", callback_data=f"ad:{uid}")],
        [Btn(text="✖ Закрыть вопрос", callback_data=f"hc:{hid}")],
    ])


def client_admin_kb(uid: int) -> Kb:
    return Kb(inline_keyboard=[
        [Btn(text="✍️ Написать", callback_data=f"ar:{uid}"), Btn(text="✅ Процедура проведена", callback_data=f"ad:{uid}")],
    ])


def done_services_kb(cfg: Config, uid: int) -> Kb:
    rows = [[Btn(text=f"{s.name} · через {s.repeat_days} дн.", callback_data=f"dv:{uid}:{s.id}")]
            for s in cfg.services.values()]
    rows.append([Btn(text="✖ Отмена", callback_data="ax")])
    return Kb(inline_keyboard=rows)


def clients_kb(rows) -> Kb:
    return Kb(inline_keyboard=[[Btn(text=(r["name"] or str(r["id"])) + (f" @{r['username']}" if r["username"] else ""),
                                    callback_data=f"cl:{r['id']}")] for r in rows])
