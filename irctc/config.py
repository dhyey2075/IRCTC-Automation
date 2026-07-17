from __future__ import annotations

import os
from dataclasses import dataclass
from pathlib import Path

from dotenv import load_dotenv

PROJECT_ROOT = Path(__file__).resolve().parent.parent
load_dotenv(PROJECT_ROOT / ".env")

BROWSER_MODES = ("launch", "connect")


@dataclass(frozen=True)
class Settings:
    base_url: str
    username: str
    password: str
    manual_login: bool
    browser_mode: str
    cdp_url: str
    use_chrome: bool
    profile_dir: Path
    headless: bool
    slow_mo_ms: int
    timeout_ms: int


def get_settings() -> Settings:
    manual_login = os.getenv("IRCTC_MANUAL_LOGIN", "false").lower() == "true"
    browser_mode = os.getenv("IRCTC_BROWSER_MODE", "connect").strip().lower()
    username = os.getenv("IRCTC_USERNAME", "").strip()
    password = os.getenv("IRCTC_PASSWORD", "").strip()
    profile_dir = Path(
        os.getenv("IRCTC_PROFILE_DIR", PROJECT_ROOT / ".browser-profile")
    ).expanduser()

    if browser_mode not in BROWSER_MODES:
        raise ValueError(
            f"IRCTC_BROWSER_MODE must be one of {BROWSER_MODES}, got {browser_mode!r}."
        )

    if not manual_login:
        missing = [
            name
            for name, value in (
                ("IRCTC_USERNAME", username),
                ("IRCTC_PASSWORD", password),
            )
            if not value
        ]
        if missing:
            raise ValueError(
                f"Set {', '.join(missing)} in IRCTC/.env (see .env.example)."
            )

    return Settings(
        base_url="https://www.irctc.co.in/eticket/train-search",
        username=username,
        password=password,
        manual_login=manual_login,
        browser_mode=browser_mode,
        cdp_url=os.getenv("IRCTC_CDP_URL", "http://127.0.0.1:9222").strip(),
        use_chrome=os.getenv("IRCTC_USE_CHROME", "true").lower() == "true",
        profile_dir=profile_dir,
        headless=os.getenv("IRCTC_HEADLESS", "false").lower() == "true",
        slow_mo_ms=int(os.getenv("IRCTC_SLOW_MO_MS", "100")),
        timeout_ms=int(os.getenv("IRCTC_TIMEOUT_MS", "30000")),
    )
