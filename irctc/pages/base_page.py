from __future__ import annotations

from playwright.sync_api import Page


class BasePage:
    DATE_FIELD = '[role="button"][aria-label="Select travel date"]'
    OVERLAY_SELECTORS = (
        '[role="listbox"]:visible',
        "p-overlaypanel:visible",
    )

    def __init__(self, page: Page) -> None:
        self.page = page

    def dismiss_overlays(self) -> None:
        date_field = self.page.locator(self.DATE_FIELD)
        if date_field.count() > 0 and date_field.get_attribute("aria-expanded") == "true":
            date_field.click()
            date_field.locator("table.ui-datepicker-calendar").wait_for(
                state="hidden",
                timeout=5000,
            )

        for _ in range(3):
            visible_overlay = any(
                self.page.locator(selector).count() > 0
                for selector in self.OVERLAY_SELECTORS
            )
            if not visible_overlay:
                break
            self.page.keyboard.press("Escape")
            self.page.wait_for_timeout(300)

        self.page.wait_for_timeout(200)
