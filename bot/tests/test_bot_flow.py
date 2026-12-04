"""Сценарии через dispatcher с фейковой сессией: ни одного запроса в Telegram."""
import datetime as dt

from dopamine_bot import scheduler
from dopamine_bot.keyboards import BOOK

from .conftest import ADMIN, CLIENT, NOW, OTHER, cb, msg

YC = "https://n1108761.yclients.ru/"


def has_book(s, uid):
    return any(b.text == BOOK and b.url == YC for b in s.buttons(uid, last_only=True))


async def test_start_menu(env):
    dp, bot, s = env
    await dp.feed_update(bot, msg(CLIENT, "/start"))
    assert "Dopamine studio" in s.last(CLIENT).text
    assert has_book(s, CLIENT)


async def test_demo_question_answer_with_yclients(env):
    dp, bot, s = env
    await dp.feed_update(bot, msg(CLIENT, "сколько стоит чистка и есть ли окна в субботу"))
    t = s.last(CLIENT).text
    assert "Ультразвуковая чистка лица" in t and "от 50 BYN" in t and "онлайн-записи" in t
    assert has_book(s, CLIENT)


async def test_every_answer_has_book_button(env):
    dp, bot, s = env
    for u in [cb(CLIENT, "pr"), cb(CLIENT, "f:contra"), cb(CLIENT, "f:address"), cb(CLIENT, "pk:face:clean:mid"),
              msg(CLIENT, "где вы"), msg(CLIENT, "как часто нужно"), msg(CLIENT, "абырвалг")]:
        await dp.feed_update(bot, u)
        assert has_book(s, CLIENT), u


async def test_picker_three_steps(env):
    dp, bot, s = env
    await dp.feed_update(bot, msg(CLIENT, "не знаю что выбрать"))
    assert "1/3" in s.last(CLIENT).text
    await dp.feed_update(bot, cb(CLIENT, "pk:face"))
    assert "2/3" in s.last(CLIENT).text
    await dp.feed_update(bot, cb(CLIENT, "pk:face:hydrate"))
    assert "3/3" in s.last(CLIENT).text
    assert [b.callback_data for b in s.buttons(CLIENT, last_only=True)][:3] == \
        ["pk:face:hydrate:low", "pk:face:hydrate:mid", "pk:face:hydrate:high"]
    await dp.feed_update(bot, cb(CLIENT, "pk:face:hydrate:low"))
    t = s.last(CLIENT).text
    assert "Альгинатная маска" in t and "от 35 BYN" in t and "косметолог" in t
    assert has_book(s, CLIENT)


async def test_hard_question_goes_to_admin_with_history_and_admin_replies(env, repo):
    dp, bot, s = env
    await dp.feed_update(bot, msg(CLIENT, "сколько стоит чистка"))
    await dp.feed_update(bot, msg(CLIENT, "я беременна, можно ли мне чистку?"))
    assert "Передаю вопрос администратору" in s.last(CLIENT).text
    card = s.last(ADMIN)
    assert "Вопрос администратору" in card.text and "беременна" in card.text
    assert "сколько стоит чистка" in card.text  # история диалога
    assert [b.callback_data for b in s.buttons(ADMIN, last_only=True)] == [f"ar:{CLIENT}", f"ad:{CLIENT}", "hc:1"]
    await dp.feed_update(bot, cb(ADMIN, f"ar:{CLIENT}"))
    await dp.feed_update(bot, msg(ADMIN, "Лучше на консультацию, подберём уход без активных средств."))
    t = s.last(CLIENT).text
    assert "Администратор" in t and "консультацию" in t
    assert has_book(s, CLIENT)
    assert repo.handoff(1)["status"] == "answered"
    assert ("admin", "💬 Администратор:\nЛучше на консультацию, подберём уход без активных средств.") in repo.history(CLIENT, 20)


async def test_ask_admin_button(env):
    dp, bot, s = env
    await dp.feed_update(bot, cb(CLIENT, "ho"))
    await dp.feed_update(bot, msg(CLIENT, "Можно прийти вдвоём с подругой?"))
    assert "вдвоём" in s.last(ADMIN).text


async def test_unknown_without_ai_shows_menu_and_handoff_button(env):
    dp, bot, s = env
    await dp.feed_update(bot, msg(CLIENT, "абырвалг"))
    assert "Не нашла" in s.last(CLIENT).text
    await dp.feed_update(bot, cb(CLIENT, "hq"))
    assert "абырвалг" in s.last(ADMIN).text


async def test_non_admin_cannot_use_admin_buttons(env, repo):
    dp, bot, s = env
    await dp.feed_update(bot, cb(OTHER, f"dv:{CLIENT}:clean_us"))
    assert repo.pending_visits(CLIENT) == []


async def test_procedure_done_then_reminder_after_n_days(env, cfg, repo):
    dp, bot, s = env
    await dp.feed_update(bot, msg(CLIENT, "/start"))
    await dp.feed_update(bot, cb(ADMIN, f"ad:{CLIENT}"))
    assert any(b.callback_data == f"dv:{CLIENT}:clean_us" for b in s.buttons(ADMIN, last_only=True))
    await dp.feed_update(bot, cb(ADMIN, f"dv:{CLIENT}:clean_us"))
    assert "26.12" in s.last(ADMIN).text and "21 дн" in s.last(ADMIN).text  # 5.12 + 21 день (интервал из config)
    n_before = len(s.sent(CLIENT))
    cfg.now = lambda: NOW + dt.timedelta(days=20)
    assert await scheduler.tick(bot, cfg, repo) == 0
    cfg.now = lambda: NOW + dt.timedelta(days=21)
    assert await scheduler.tick(bot, cfg, repo) == 1
    assert len(s.sent(CLIENT)) == n_before + 1
    t = s.last(CLIENT).text
    assert "Время следующей процедуры курса" in t and "Ультразвуковая чистка" in t
    assert has_book(s, CLIENT)
    assert await scheduler.tick(bot, cfg, repo) == 0  # повторно не шлём


async def test_admin_clients_list_and_card(env):
    dp, bot, s = env
    await dp.feed_update(bot, msg(CLIENT, "где вы"))
    await dp.feed_update(bot, msg(ADMIN, "/clients"))
    assert any(b.callback_data == f"cl:{CLIENT}" for b in s.buttons(ADMIN, last_only=True))
    await dp.feed_update(bot, cb(ADMIN, f"cl:{CLIENT}"))
    assert "где вы" in s.last(ADMIN).text


async def test_demo_commands(env, cfg, repo):
    dp, bot, s = env
    await dp.feed_update(bot, msg(OTHER, "/demo_admin"))
    assert OTHER in cfg.admin_ids
    repo.touch_user(CLIENT, "U", "u")
    repo.mark_done(CLIENT, "back_massage")
    await dp.feed_update(bot, msg(CLIENT, "/demo_remind"))
    assert "Массаж спины" in s.last(CLIENT).text
    await dp.feed_update(bot, msg(CLIENT, "/demo_reset"))
    assert repo.user(CLIENT) is None and repo.history(CLIENT, 10) == []
    await dp.feed_update(bot, msg(OTHER, "/demo_admin"))
    assert OTHER not in cfg.admin_ids


async def test_demo_commands_off_without_demo_mode(env, cfg):
    dp, bot, s = env
    cfg.demo_mode = False
    await dp.feed_update(bot, msg(OTHER, "/demo_admin"))
    assert OTHER not in cfg.admin_ids
