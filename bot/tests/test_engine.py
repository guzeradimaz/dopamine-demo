import pytest

from dopamine_bot import engine, texts

DEMO_Q = "Сколько стоит чистка и есть ли окна в субботу?"


def test_demo_question_price_and_slots(cfg):
    r = engine.analyze(cfg, DEMO_Q)
    assert r.kind == "answer"
    assert r.services == ["clean_us", "clean_combo"] and r.faq == ["slots"]
    t = texts.answer(cfg, r)
    assert "от 50 BYN" in t and "от 75 BYN" in t and "онлайн-записи" in t and "примерн" in t


@pytest.mark.parametrize("q,services", [
    ("ультразвуковая чистка сколько?", ["clean_us"]),
    ("цена массажа спины", ["back_massage"]),
    ("сколько стоит массаж", ["face_massage", "back_massage", "full_massage"]),
    ("пилинг тела", ["body_scrub"]),
    ("пилинг лица цена", ["peel"]),
    ("альгинатная маска", ["mask"]),
])
def test_service_matching(cfg, q, services):
    assert engine.analyze(cfg, q).services == services


@pytest.mark.parametrize("q,kind,extra", [
    ("Где вы находитесь?", "answer", {"faq": ["address"]}),
    ("какие противопоказания", "answer", {"faq": ["contra"]}),
    ("прайс скиньте", "answer", {"price_list": True}),
    ("что мне подойдёт?", "picker", {}),
    ("Здравствуйте", "greeting", {}),
    ("можно ли чистку если я беременна", "handoff", {"reason": "risky"}),
    ("у меня аллергия на кремы, что делать", "handoff", {"reason": "risky"}),
    ("позовите администратора", "handoff", {"reason": "human"}),
    ("абырвалг", "unknown", {}),
])
def test_intents(cfg, q, kind, extra):
    r = engine.analyze(cfg, q)
    assert r.kind == kind
    for k, v in extra.items():
        assert getattr(r, k) == v


def test_risky_beats_price(cfg):
    # даже если в вопросе есть процедура и цена - вопрос про здоровье уходит к человеку
    assert engine.analyze(cfg, "сколько стоит чистка при акне и розацеа").kind == "handoff"


@pytest.mark.parametrize("zone,goal,budget,ids,ok", [
    ("face", "clean", "low", ["clean_us"], True),
    ("face", "clean", "mid", ["clean_us", "peel"], True),
    ("face", "clean", "high", ["clean_combo"], False),
    ("face", "hydrate", "low", ["mask"], True),
    ("body", "relax", "low", ["back_massage"], True),
    ("body", "relax", "high", ["full_massage"], True),
    ("body", "hydrate", "low", ["body_wrap"], False),
])
def test_picker(cfg, zone, goal, budget, ids, ok):
    assert engine.pick(cfg, zone, goal, budget) == (ids, ok)


def test_picker_always_gives_something(cfg):
    for z in cfg.picker["zones"]:
        for g in cfg.picker["goals"]:
            for b in cfg.picker["budgets"]:
                ids, _ = engine.pick(cfg, z["id"], g["id"], b["id"])
                assert 1 <= len(ids) <= 2


def test_booking_url_general_and_deep_link(cfg):
    assert engine.booking_url(cfg) == "https://n1108761.yclients.ru/"
    assert engine.booking_url(cfg, "clean_us") == "https://n1108761.yclients.ru/"  # шаблона нет -> общая страница
    cfg.raw["booking"]["service_url_template"] = "https://n1108761.yclients.ru/company/1/personal/select-time?o=s{id}"
    cfg.services["clean_us"].yclients_id = 777
    assert engine.booking_url(cfg, "clean_us").endswith("o=s777")
    assert engine.booking_url(cfg, "peel") == "https://n1108761.yclients.ru/"  # у услуги нет id


def test_placeholders_are_marked(cfg, raw, faq):
    assert "примерн" in raw["_comment"].lower() and "демо" in raw["_comment"].lower()
    assert "примерн" in raw["price_note"].lower()
    assert "примерно, демо" in texts.price_list(cfg)


def test_faq_has_no_medical_promises(faq):
    bad = ["вылеч", "гарантир", "избавит", "100%", "безопасно для всех", "навсегда"]
    for it in faq["items"]:
        a = it["answer"].lower()
        assert not any(b in a for b in bad), it["id"]
    contra = next(it for it in faq["items"] if it["id"] == "contra")["answer"]
    assert "уточнит косметолог" in contra


def test_no_long_dashes_in_copy(raw, faq):
    import json
    blob = json.dumps([raw, faq], ensure_ascii=False)
    assert "—" not in blob and "–" not in blob
