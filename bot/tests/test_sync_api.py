from aiohttp.test_utils import TestClient, TestServer

from dopamine_bot import sync_public
from dopamine_bot.api import create_app


def test_public_data_is_in_sync():
    assert sync_public.TARGET.read_text(encoding="utf-8") == sync_public.render(), \
        "public/data/data.js устарел: python -m dopamine_bot.sync_public"
    site = sync_public.SITE.read_text(encoding="utf-8")
    assert sync_public.render_site(site) == site, "цены на сайте устарели: python -m dopamine_bot.sync_public"
    assert "от 50 BYN" in site and "примерные (демо)" in site


async def test_api_health_and_answer(cfg):
    async with TestClient(TestServer(create_app(cfg))) as c:
        r = await c.get("/api/health")
        assert (await r.json())["ok"] is True
        r = await c.post("/api/answer", json={"text": "сколько стоит чистка и есть ли окна в субботу"})
        d = await r.json()
        assert d["kind"] == "answer" and "от 50 BYN" in d["text"] and d["booking_url"] == "https://n1108761.yclients.ru/"
        r = await c.post("/api/answer", json={"text": "у меня герпес, можно?"})
        assert (await r.json())["kind"] == "handoff"
        r = await c.post("/api/answer", json={"text": ""})
        assert r.status == 400


def test_check_runs_without_token(capsys):
    from dopamine_bot.main import check
    assert check() == 0
    assert "token=missing" in capsys.readouterr().out
