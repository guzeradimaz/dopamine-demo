"""Загрузка config.json, faq.json (данные студии) и переменных окружения (.env)."""
from __future__ import annotations

import json
import os
from dataclasses import dataclass, field
from datetime import datetime
from pathlib import Path
from zoneinfo import ZoneInfo

BOT_DIR = Path(__file__).resolve().parent.parent
DEFAULT_CONFIG = BOT_DIR / "config.json"
DEFAULT_FAQ = BOT_DIR / "faq.json"


def _load_dotenv() -> None:
    try:
        from dotenv import load_dotenv
    except ImportError:  # pragma: no cover
        return
    load_dotenv(BOT_DIR / ".env")


@dataclass
class Service:
    id: str
    name: str
    category: str
    zone: str
    goal: str
    price_from: int
    duration: int
    repeat_days: int
    yclients_id: int | str | None = None
    keys: list[str] = field(default_factory=list)


@dataclass
class Config:
    raw: dict
    faq: dict
    services: dict[str, Service]
    tz: ZoneInfo
    token: str = ""
    admin_ids: set[int] = field(default_factory=set)
    demo_mode: bool = True
    db_path: str = str(BOT_DIR / "data" / "dopamine.db")
    http_host: str = "127.0.0.1"
    http_port: int = 8819
    anthropic_key: str = ""

    @property
    def business(self) -> dict:
        return self.raw["business"]

    @property
    def booking(self) -> dict:
        return self.raw["booking"]

    @property
    def picker(self) -> dict:
        return self.raw["picker"]

    @property
    def handoff(self) -> dict:
        return self.raw["handoff"]

    @property
    def categories(self) -> list[dict]:
        return self.raw["categories"]

    @property
    def faq_items(self) -> dict[str, dict]:
        return {it["id"]: it for it in self.faq["items"]}

    @property
    def ai_model(self) -> str:
        return os.getenv("AI_MODEL") or self.raw.get("ai", {}).get("model", "claude-sonnet-5")

    @property
    def ai_max_tokens(self) -> int:
        return int(self.raw.get("ai", {}).get("max_tokens", 400))

    def now(self) -> datetime:
        """Местное время без tzinfo (все даты в БД - местные)."""
        return datetime.now(self.tz).replace(tzinfo=None, microsecond=0)

    def is_admin(self, user_id: int) -> bool:
        return user_id in self.admin_ids


def parse_config(raw: dict, faq: dict, **env) -> Config:
    services = {}
    for s in raw["services"]:
        services[s["id"]] = Service(
            id=s["id"], name=s["name"], category=s["category"], zone=s["zone"], goal=s["goal"],
            price_from=int(s["price_from"]), duration=int(s["duration"]), repeat_days=int(s["repeat_days"]),
            yclients_id=s.get("yclients_id"), keys=list(s.get("keys", [])),
        )
    return Config(raw=raw, faq=faq, services=services, tz=ZoneInfo(raw.get("timezone", "Europe/Minsk")), **env)


def load_config(path: str | Path | None = None, faq_path: str | Path | None = None) -> Config:
    _load_dotenv()
    path = Path(path or os.getenv("CONFIG_PATH") or DEFAULT_CONFIG)
    faq_path = Path(faq_path or os.getenv("FAQ_PATH") or DEFAULT_FAQ)
    raw = json.loads(path.read_text(encoding="utf-8"))
    faq = json.loads(faq_path.read_text(encoding="utf-8"))
    admins = {int(x) for x in os.getenv("ADMIN_IDS", "").replace(" ", "").split(",") if x}
    env = dict(
        token=os.getenv("BOT_TOKEN", ""),
        admin_ids=admins,
        demo_mode=os.getenv("DEMO_MODE", "1") == "1",
        anthropic_key=os.getenv("ANTHROPIC_API_KEY", ""),
        http_host=os.getenv("HTTP_HOST", "127.0.0.1"),
        http_port=int(os.getenv("HTTP_PORT", "8819")),
    )
    if os.getenv("DB_PATH"):
        env["db_path"] = os.getenv("DB_PATH")
    return parse_config(raw, faq, **env)
