from __future__ import annotations

from contextlib import contextmanager
from typing import Iterator

from playwright.sync_api import Browser, BrowserContext, Page, Playwright, sync_playwright

from irctc.config import Settings

STEALTH_INIT_SCRIPT = """
Object.defineProperty(navigator, 'webdriver', {
  get: () => undefined,
});
"""

CHROME_ARGS = [
    "--disable-blink-features=AutomationControlled",
    "--no-first-run",
    "--no-default-browser-check",
]


class BrowserManager:
    """Launches Playwright browser or attaches to a real Chrome via CDP."""

    def __init__(self, settings: Settings) -> None:
        self._settings = settings
        self._playwright: Playwright | None = None
        self._browser: Browser | None = None
        self._context: BrowserContext | None = None
        self._owns_context = False

    def start(self) -> Page:
        self._playwright = sync_playwright().start()

        if self._settings.browser_mode == "connect":
            return self._connect_existing_chrome()

        return self._launch_chrome()

    def _connect_existing_chrome(self) -> Page:
        try:
            self._browser = self._playwright.chromium.connect_over_cdp(
                self._settings.cdp_url
            )
        except Exception as exc:
            raise RuntimeError(
                "Could not connect to Chrome. Start it first with:\n"
                "  ./scripts/start-chrome.sh\n"
                f"CDP URL: {self._settings.cdp_url}\n"
                f"Original error: {exc}"
            ) from exc

        if not self._browser.contexts:
            raise RuntimeError(
                "Connected to Chrome but no browser contexts were found."
            )

        self._context = self._browser.contexts[0]
        self._context.set_default_timeout(self._settings.timeout_ms)
        return self._pick_page(self._context)

    def _launch_chrome(self) -> Page:
        self._settings.profile_dir.mkdir(parents=True, exist_ok=True)

        launch_kwargs = {
            "user_data_dir": str(self._settings.profile_dir),
            "headless": self._settings.headless,
            "slow_mo": self._settings.slow_mo_ms,
            "locale": "en-IN",
            "timezone_id": "Asia/Kolkata",
            "viewport": {"width": 1440, "height": 900},
            "args": CHROME_ARGS,
            "ignore_default_args": ["--enable-automation"],
        }

        if self._settings.use_chrome:
            launch_kwargs["channel"] = "chrome"

        self._context = self._playwright.chromium.launch_persistent_context(
            **launch_kwargs
        )
        self._context.add_init_script(STEALTH_INIT_SCRIPT)
        self._context.set_default_timeout(self._settings.timeout_ms)
        self._owns_context = True

        return self._pick_page(self._context)

    @staticmethod
    def _pick_page(context: BrowserContext) -> Page:
        for page in context.pages:
            if "irctc.co.in" in page.url:
                return page
        if context.pages:
            return context.pages[0]
        return context.new_page()

    def stop(self) -> None:
        if self._owns_context and self._context is not None:
            self._context.close()

        if self._playwright is not None:
            self._playwright.stop()


@contextmanager
def browser_page(settings: Settings) -> Iterator[Page]:
    manager = BrowserManager(settings)
    page = manager.start()
    try:
        yield page
    finally:
        manager.stop()
