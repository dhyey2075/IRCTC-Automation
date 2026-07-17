from __future__ import annotations

from playwright.sync_api import Locator, Page, TimeoutError as PlaywrightTimeoutError

from irctc.exceptions import ClassNotAvailableError, TrainNotFoundError
from irctc.pages.base_page import BasePage


class TrainResultsPage(BasePage):
    """Page object for IRCTC train search results."""

    RESULTS_CONTAINER = ".train-list-container"
    TRAIN_CARD = ".train-card"
    TRAIN_NUMBER = ".train-number"
    TRAIN_NAME = ".train-name"
    CLASS_BADGE = ".date-badge"
    CHECK_AVAILABILITY = "button.btn-availability"

    def wait_for_results(self) -> None:
        self.page.locator(self.RESULTS_CONTAINER).wait_for(state="visible")
        self.page.locator(self.TRAIN_CARD).first.wait_for(state="visible")

    def get_train_container(self, train_number: str) -> Locator:
        container = self.page.locator("app-train-avl-enq").filter(
            has=self.page.locator(self.TRAIN_NUMBER, has_text=train_number)
        )
        if container.count() == 0:
            listed = self._list_train_numbers()
            raise TrainNotFoundError(
                f"Train {train_number} not found in results."
                + (f" Trains shown: {', '.join(listed)}" if listed else "")
            )

        container.first.wait_for(state="visible")
        return container.first

    def get_offered_classes(self, train_number: str) -> list[str]:
        container = self.get_train_container(train_number)
        card = container.locator(self.TRAIN_CARD)
        return [
            badge.strip()
            for badge in card.locator(self.CLASS_BADGE).all_text_contents()
            if badge.strip()
        ]

    def open_availability(self, train_number: str, travel_class: str) -> Locator:
        container = self.get_train_container(train_number)
        card = container.locator(self.TRAIN_CARD)
        train_name = card.locator(self.TRAIN_NAME).inner_text().strip()

        offered_classes = self.get_offered_classes(train_number)
        if travel_class not in offered_classes:
            raise ClassNotAvailableError(
                f"Class {travel_class} is not offered on train {train_number} "
                f"({train_name}). Available classes: {', '.join(offered_classes)}"
            )

        card.scroll_into_view_if_needed()
        card.locator(self.CHECK_AVAILABILITY).click()
        return container

    def _list_train_numbers(self) -> list[str]:
        numbers = self.page.locator(self.TRAIN_NUMBER).all_text_contents()
        return [number.strip() for number in numbers if number.strip()]
