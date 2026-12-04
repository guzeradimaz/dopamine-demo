"""Claude-помощник только сопоставляет вопрос с FAQ. Реальный API не вызывается: клиент - подделка."""
from types import SimpleNamespace

from dopamine_bot import ai, engine, texts
from dopamine_bot.handlers.client import respond

from .conftest import CLIENT, user


class FakeMessages:
    def __init__(self, text=None, exc=None, stop="end_turn"):
        self.text, self.exc, self.stop, self.calls = text, exc, stop, []

    async def create(self, **kw):
        self.calls.append(kw)
        if self.exc:
            raise self.exc
        return SimpleNamespace(stop_reason=self.stop, content=[SimpleNamespace(type="text", text=self.text)])


def fake(**kw):
    return SimpleNamespace(messages=FakeMessages(**kw))


async def test_no_key_means_no_client_and_menu(cfg):
    assert ai.make_client(cfg) is None
    assert await ai.classify(cfg, "абырвалг", None) is None


async def test_system_prompt_forbids_medical_advice(cfg):
    c = fake(text='{"faq_ids": ["address"], "service_ids": [], "handoff": false}')
    r = await ai.classify(cfg, "а вы вообще где", c)
    assert r.kind == "answer" and r.faq == ["address"]
    call = c.messages.calls[0]
    assert call["model"] == "claude-sonnet-5"
    assert "Не давай медицинских рекомендаций" in call["system"]
    assert "НЕ отвечаешь клиенту сам" in call["system"]
    assert "contra" in call["system"] and "clean_us" in call["system"]  # каталог id передан


async def test_model_free_text_never_reaches_client(cfg):
    # даже если модель «насоветует» лишнего, клиенту уходит только текст из faq.json
    c = fake(text='Примите антигистаминное и приходите. {"faq_ids": ["contra"], "service_ids": [], "handoff": false}')
    r = await ai.classify(cfg, "кому нельзя к вам", c)
    out = texts.answer(cfg, r)
    assert "антигистамин" not in out and "уточнит косметолог" in out


async def test_unknown_ids_filtered_and_empty_is_none(cfg):
    r = await ai.classify(cfg, "x", fake(text='{"faq_ids": ["made_up"], "service_ids": ["botox"], "handoff": false}'))
    assert r is None


async def test_handoff_refusal_and_errors(cfg):
    assert (await ai.classify(cfg, "x", fake(text='{"handoff": true}'))).kind == "handoff"
    assert (await ai.classify(cfg, "x", fake(text="", stop="refusal"))).kind == "handoff"
    assert await ai.classify(cfg, "x", fake(exc=RuntimeError("network"))) is None
    assert await ai.classify(cfg, "x", fake(text="не JSON")) is None


async def test_medical_question_never_sent_to_model(env, cfg, repo):
    dp, bot, s = env
    c = fake(text='{"faq_ids": ["prep"], "service_ids": [], "handoff": false}')
    repo.touch_user(CLIENT, "U", "u")
    res = await respond(bot, cfg, repo, user(CLIENT), "я кормлю грудью, можно мне пилинг?", c)
    assert res.kind == "handoff" and c.messages.calls == []  # отсекли правилами до ИИ


async def test_unknown_goes_to_ai_then_answer(env, cfg, repo):
    dp, bot, s = env
    c = fake(text='{"faq_ids": ["prep"], "service_ids": ["clean_us"], "handoff": false}')
    res = await respond(bot, cfg, repo, user(CLIENT), "собираюсь к вам впервые, что учесть", c)
    assert len(c.messages.calls) == 1 and res.kind == "answer"
    assert "Ультразвуковая чистка" in s.last(CLIENT).text
    assert any(b.url == engine.booking_url(cfg) for b in s.buttons(CLIENT, last_only=True))


def test_make_client_with_key_builds_sdk_client(cfg):
    cfg.anthropic_key = "sk-test-not-real"
    c = ai.make_client(cfg)  # объект создаётся, запросов не делаем
    from anthropic import AsyncAnthropic
    assert isinstance(c, AsyncAnthropic)
