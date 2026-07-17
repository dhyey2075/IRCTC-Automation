from __future__ import annotations

import re

from playwright.sync_api import Page


class StationCombobox:
    """Handles IRCTC station autocomplete comboboxes."""

    OVERLAY_INPUT = (
        'input[type="text"]:visible, '
        '[role="searchbox"]:visible, '
        '[role="combobox"] input:visible'
    )

    def __init__(self, page: Page) -> None:
        self.page = page

    def select(self, aria_label: str, station: str) -> None:
        combobox = self.page.get_by_role("combobox", name=aria_label)
        combobox.wait_for(state="visible")
        combobox.click()

        search_input = self.page.locator(self.OVERLAY_INPUT).last
        search_input.wait_for(state="visible")
        search_input.fill(station)

        pattern = re.compile(re.escape(station), re.IGNORECASE)
        option = self.page.get_by_role("option", name=pattern).first
        option.wait_for(state="visible")
        option.click()

        self._wait_for_dropdown_close()

    def _wait_for_dropdown_close(self) -> None:
        listbox = self.page.locator('[role="listbox"]:visible')
        if listbox.count() == 0:
            return

        try:
            listbox.first.wait_for(state="hidden", timeout=3000)
        except Exception:
            self.page.keyboard.press("Escape")

        self.page.wait_for_timeout(200)
