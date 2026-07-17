from __future__ import annotations

from datetime import date, datetime

from playwright.sync_api import Locator, Page


class DatePicker:
    """Handles IRCTC inline PrimeNG datepicker on the train search form."""

    DATE_FIELD = '[role="button"][aria-label="Select travel date"]'
    CALENDAR_TABLE = "table.ui-datepicker-calendar"
    MONTH_LABEL = ".ui-datepicker-month"
    YEAR_LABEL = ".ui-datepicker-year"
    PREV_MONTH = "a.ui-datepicker-prev"
    NEXT_MONTH = "a.ui-datepicker-next"
    DAY_LINK = "td:not(.ui-datepicker-other-month) a.ui-state-default"

    def __init__(self, page: Page) -> None:
        self.page = page

    def select(self, travel_date: date) -> None:
        date_field = self.page.locator(self.DATE_FIELD)
        self._open(date_field)
        self._navigate_to_month(date_field, travel_date)
        self._click_day(date_field, travel_date.day)
        self._ensure_closed(date_field)

    def _open(self, date_field: Locator) -> None:
        date_field.wait_for(state="visible")
        if date_field.get_attribute("aria-expanded") != "true":
            date_field.click()

        date_field.locator(self.CALENDAR_TABLE).wait_for(state="visible")

    def _navigate_to_month(self, date_field: Locator, travel_date: date) -> None:
        target = date(travel_date.year, travel_date.month, 1)

        for _ in range(24):
            current = self._current_calendar_month(date_field)
            if current == target:
                return

            if current < target:
                date_field.locator(self.NEXT_MONTH).click()
            else:
                date_field.locator(self.PREV_MONTH).click()

        raise RuntimeError(
            f"Could not navigate calendar to "
            f"{travel_date.strftime('%B %Y')}."
        )

    def _click_day(self, date_field: Locator, day: int) -> None:
        day_link = date_field.locator(self.DAY_LINK).get_by_text(
            str(day),
            exact=True,
        )
        day_link.wait_for(state="visible")
        day_link.click()

    def _ensure_closed(self, date_field: Locator) -> None:
        try:
            self.page.wait_for_function(
                """(selector) => {
                    const el = document.querySelector(selector);
                    return el && el.getAttribute('aria-expanded') === 'false';
                }""",
                arg=self.DATE_FIELD,
                timeout=3000,
            )
        except Exception:
            if date_field.get_attribute("aria-expanded") == "true":
                date_field.click()

        date_field.locator(self.CALENDAR_TABLE).wait_for(state="hidden", timeout=5000)

    def _current_calendar_month(self, date_field: Locator) -> date:
        month_name = date_field.locator(self.MONTH_LABEL).inner_text().strip()
        year = int(date_field.locator(self.YEAR_LABEL).inner_text().strip())
        month_index = datetime.strptime(month_name, "%B").month
        return date(year, month_index, 1)
