from __future__ import annotations

from datetime import date

from irctc.pages.base_page import BasePage
from irctc.pages.date_picker import DatePicker
from irctc.pages.station_combobox import StationCombobox


class TrainSearchPage(BasePage):
    """Page object for the IRCTC train search landing page."""

    HEADER_LOGIN_BUTTON = "header .navbar-actions button.btn-login, header button.btn-login"
    SEARCH_FORM = "form"
    SEARCH_TRAINS_BUTTON = ".search-btn-col button.search-btn, button.search-btn"

    def __init__(self, page) -> None:
        super().__init__(page)
        self._station_combobox = StationCombobox(page)
        self._date_picker = DatePicker(page)

    def open(self, url: str) -> None:
        self.page.goto(url, wait_until="domcontentloaded")

    def click_login(self) -> None:
        login_button = self.page.locator(self.HEADER_LOGIN_BUTTON)
        if login_button.count() == 0:
            login_button = self.page.get_by_role("button", name="LOGIN")
        else:
            login_button = login_button.first

        login_button.wait_for(state="visible")
        login_button.scroll_into_view_if_needed()
        login_button.click()

    def select_source(self, station: str) -> None:
        self._station_combobox.select("From station", station)

    def select_destination(self, station: str) -> None:
        self._station_combobox.select("To station", station)

    def select_date(self, travel_date: date) -> None:
        self._date_picker.select(travel_date)

    def click_search_trains(self) -> None:
        self.dismiss_overlays()

        search_button = self.page.get_by_role("button", name="Search Trains")
        search_button.wait_for(state="visible")
        search_button.scroll_into_view_if_needed()

        try:
            search_button.click(timeout=5000)
            return
        except Exception:
            pass

        fallback = self.page.locator(self.SEARCH_TRAINS_BUTTON).first
        fallback.wait_for(state="visible")
        fallback.scroll_into_view_if_needed()
        fallback.click(force=True)

    def fill_journey(
        self,
        source: str,
        destination: str,
        travel_date: date,
    ) -> None:
        self.select_source(source)
        self.select_destination(destination)
        self.select_date(travel_date)
        self.dismiss_overlays()
