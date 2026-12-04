"""Тексты бота (HTML). Короткие: не больше 3 строк на сообщение там, где это возможно."""
from __future__ import annotations

from html import escape

from .config import Config, Service
from .engine import Result


def dur(m: int) -> str:
    h, r = divmod(m, 60)
    return f"{h} ч {r} мин" if h and r else f"{h} ч" if h else f"{r} мин"


def svc_line(s: Service) -> str:
    return f"• <b>{escape(s.name)}</b> - от {s.price_from} BYN, ~{dur(s.duration)}"


def greeting(cfg: Config) -> str:
    b = cfg.business
    return (f"Здравствуйте! Это помощник <b>{escape(b['name'])}</b> 💆‍♀️\n"
            "Подскажу цены, подберу процедуру, передам вопрос администратору.\n"
            "Напишите вопрос или выберите кнопку.")


def menu() -> str:
    return "Чем помочь?"


def price_list(cfg: Config) -> str:
    out = ["<b>Прайс</b> (примерно, демо)"]
    for c in cfg.categories:
        out.append(f"\n<b>{escape(c['name'])}</b>")
        out += [svc_line(s) for s in cfg.services.values() if s.category == c["id"]]
    out.append(f"\n<i>{escape(cfg.raw['price_note'])}</i>")
    return "\n".join(out)


def answer(cfg: Config, res: Result) -> str:
    if res.price_list:
        return price_list(cfg)
    lines = [svc_line(cfg.services[sid]) for sid in res.services]
    if res.services:
        lines.append("<i>Цены примерные (демо).</i>")
    items = cfg.faq_items
    lines += [items[fid]["answer"] for fid in res.faq]
    return "\n".join(lines)


def faq_answer(cfg: Config, fid: str) -> str:
    return cfg.faq_items[fid]["answer"]


def unknown() -> str:
    return "Не нашла точного ответа 🙈 Выберите тему или передайте вопрос администратору."


def handoff_client(reason: str) -> str:
    if reason == "risky":
        return "Это лучше уточнит косметолог лично. Передаю вопрос администратору - ответ придёт сюда."
    return "Передаю администратору - ответ придёт сюда."


def handoff_admin(user_name: str, username: str | None, question: str, history: list[tuple[str, str]]) -> str:
    who = escape(user_name) + (f" (@{escape(username)})" if username else "")
    out = [f"🙋 <b>Вопрос администратору</b>", f"От: {who}", f"«{escape(question)}»"]
    if history:
        out.append("\n<b>Диалог:</b>")
        role = {"client": "👤", "bot": "🤖", "admin": "🧑‍💼"}
        out += [f"{role.get(r, '•')} {escape(t[:200])}" for r, t in history]
    return "\n".join(out)


def admin_reply_to_client(text: str) -> str:
    return f"💬 <b>Администратор:</b>\n{escape(text)}"


def picker_q(step: int) -> str:
    return ["<b>Подбор процедуры</b> · 1/3\nКакая зона?",
            "<b>Подбор процедуры</b> · 2/3\nКакая цель?",
            "<b>Подбор процедуры</b> · 3/3\nКакой бюджет?"][step]


def picker_result(cfg: Config, ids: list[str], in_budget: bool) -> str:
    head = "Вам подойдёт:" if in_budget else "В этом бюджете нет, ближе всего:"
    lines = [head] + [svc_line(cfg.services[i]) for i in ids]
    lines.append("<i>Цены примерные (демо). Окончательно процедуру выберет косметолог.</i>")
    return "\n".join(lines)


def reminder(cfg: Config, s: Service) -> str:
    return (f"Время следующей процедуры курса ✨\n<b>{escape(s.name)}</b> - прошло {s.repeat_days} дн.\n"
            "Выберите удобное время:")
