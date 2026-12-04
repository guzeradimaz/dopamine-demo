import datetime as dt
import json
from pathlib import Path

import pytest
from aiogram import Bot
from aiogram.client.session.base import BaseSession
from aiogram.methods import EditMessageText, SendMessage, TelegramMethod
from aiogram.types import CallbackQuery, Chat, Message, Update, User

from dopamine_bot.config import parse_config
from dopamine_bot.db import Repo

BOT = Path(__file__).resolve().parents[1]
NOW = dt.datetime(2026, 12, 5, 12, 0)  # суббота, полдень
ADMIN, CLIENT, OTHER = 111, 222, 333


@pytest.fixture(autouse=True)
def _no_real_keys(monkeypatch):
    # тесты никогда не ходят в настоящий Claude API и Telegram
    monkeypatch.delenv("ANTHROPIC_API_KEY", raising=False)
    monkeypatch.delenv("BOT_TOKEN", raising=False)


@pytest.fixture
def raw():
    return json.loads((BOT / "config.json").read_text(encoding="utf-8"))


@pytest.fixture
def faq():
    return json.loads((BOT / "faq.json").read_text(encoding="utf-8"))


@pytest.fixture
def cfg(raw, faq):
    c = parse_config(raw, faq, admin_ids={ADMIN}, demo_mode=True)
    c.now = lambda: NOW
    return c


@pytest.fixture
def repo(cfg):
    return Repo(cfg, ":memory:")


class FakeSession(BaseSession):
    """Сессия без сети: запоминает все вызовы Bot API."""

    def __init__(self):
        super().__init__()
        self.calls: list[TelegramMethod] = []

    async def close(self):
        pass

    async def stream_content(self, *a, **kw):  # pragma: no cover
        yield b""

    async def make_request(self, bot, method, timeout=None):
        self.calls.append(method)
        if isinstance(method, (SendMessage, EditMessageText)):
            return Message(message_id=len(self.calls), date=dt.datetime.now(),
                           chat=Chat(id=getattr(method, "chat_id", 0) or 0, type="private"), text=method.text)
        return True

    def sent(self, chat_id):
        return [m for m in self.calls if isinstance(m, SendMessage) and m.chat_id == chat_id]

    def texts(self, chat_id):
        return [m.text for m in self.sent(chat_id)]

    def last(self, chat_id):
        return self.sent(chat_id)[-1]

    def buttons(self, chat_id, last_only=False):
        out = []
        for m in (self.sent(chat_id)[-1:] if last_only else self.sent(chat_id)):
            rm = m.reply_markup
            if rm is not None and hasattr(rm, "inline_keyboard"):
                out += [b for row in rm.inline_keyboard for b in row]
        return out


def user(uid):
    return User(id=uid, is_bot=False, first_name=f"U{uid}", username=f"u{uid}")


def msg(uid, text):
    return Update(update_id=1, message=Message(message_id=1, date=dt.datetime.now(), chat=Chat(id=uid, type="private"),
                                               from_user=user(uid), text=text))


def cb(uid, data):
    m = Message(message_id=5, date=dt.datetime.now(), chat=Chat(id=uid, type="private"), text="x")
    return Update(update_id=2, callback_query=CallbackQuery(id="c", from_user=user(uid), chat_instance="i", data=data, message=m))


@pytest.fixture
def env(cfg, repo):
    from dopamine_bot.main import build_dispatcher

    dp = build_dispatcher(cfg, repo)
    s = FakeSession()
    bot = Bot("123456:" + "A" * 35, session=s)
    return dp, bot, s
