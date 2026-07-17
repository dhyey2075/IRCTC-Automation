from __future__ import annotations

from playwright.sync_api import Page

from irctc.config import Settings
from irctc.pages.login_page import LoginPage
from irctc.pages.train_search_page import TrainSearchPage


class LoginFlow:
    """Orchestrates navigation to train search and IRCTC login."""

    def __init__(self, page: Page, settings: Settings) -> None:
        self._settings = settings
        self._train_search_page = TrainSearchPage(page)
        self._login_page = LoginPage(page)

    def run(self) -> None:
        self._train_search_page.open(self._settings.base_url)
        self._train_search_page.click_login()
        self._login_page.wait_for_form()
        self._login_page.login(
            username=self._settings.username,
            password=self._settings.password,
        )
