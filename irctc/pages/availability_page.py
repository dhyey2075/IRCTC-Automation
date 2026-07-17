from __future__ import annotations

import re

from playwright.sync_api import Locator, TimeoutError as PlaywrightTimeoutError

from irctc.exceptions import AvailabilityReadError, BookingActionError
from irctc.models import AvailabilityResult
from irctc.pages.base_page import BasePage
from irctc.utils.availability import parse_availability_status


class AvailabilityPage(BasePage):
    """Reads class availability and starts booking when tickets are available."""

    BOOK_BUTTON = re.compile(r"book now|book ticket|continue", re.I)

    def check_class(
        self,
        container: Locator,
        train_number: str,
        train_name: str,
        travel_class: str,
    ) -> AvailabilityResult:
        self._select_class(container, travel_class)
        panel_text = self._read_panel_text(container, travel_class)
        status, details, is_bookable = parse_availability_status(panel_text)

        if is_bookable:
            message = f"Tickets available for train {train_number} ({train_name}) in {travel_class}: {details}"
        elif status == "WL":
            message = (
                f"Train {train_number} ({train_name}) is waitlisted in {travel_class}: {details}"
            )
        elif status == "RAC":
            message = (
                f"Train {train_number} ({train_name}) is RAC in {travel_class}: {details}"
            )
        else:
            message = (
                f"Train {train_number} ({train_name}) is not available in {travel_class}: {details}"
            )

        return AvailabilityResult(
            train_number=train_number,
            train_name=train_name,
            travel_class=travel_class,
            status=status,
            details=details,
            is_bookable=is_bookable,
            message=message,
        )

    def proceed_to_booking(self, container: Locator) -> None:
        book_button = container.get_by_role("button", name=self.BOOK_BUTTON)
        if book_button.count() == 0:
            book_button = container.locator(
                "button:has-text('Book'), button:has-text('BOOK'), a:has-text('Book')"
            )

        if book_button.count() == 0:
            raise BookingActionError(
                "Tickets appear available, but no Book/Continue button was found."
            )

        target = book_button.first
        target.wait_for(state="visible", timeout=10000)
        target.scroll_into_view_if_needed()
        target.click()

    def _select_class(self, container: Locator, travel_class: str) -> None:
        selectors = (
            f".class-item:has-text('{travel_class}')",
            f".coach-item:has-text('{travel_class}')",
            f"[class*='class']:has-text('{travel_class}')",
            f"button:has-text('{travel_class}')",
            f".date-badge:has-text('{travel_class}')",
        )

        for selector in selectors:
            option = container.locator(selector)
            if option.count() > 0 and option.first.is_visible():
                option.first.click()
                self.page.wait_for_timeout(500)
                return

        class_label = container.get_by_text(travel_class, exact=True)
        if class_label.count() > 0:
            class_label.first.click()
            self.page.wait_for_timeout(500)
            return

        raise AvailabilityReadError(
            f"Could not select class {travel_class} in the availability panel."
        )

    def _read_panel_text(self, container: Locator, travel_class: str) -> str:
        try:
            container.locator(
                ".availability-panel, .avl-enq, .class-availability, .train-card"
            ).first.wait_for(state="visible", timeout=15000)
        except PlaywrightTimeoutError:
            pass

        chunks = [
            container.inner_text(),
            self._text_if_visible(container.locator(".availability-panel")),
            self._text_if_visible(container.locator(".class-availability")),
            self._text_if_visible(container.locator("app-book-now-confirmation")),
        ]
        panel_text = "\n".join(chunk for chunk in chunks if chunk)

        if not panel_text.strip():
            raise AvailabilityReadError(
                f"Availability panel for class {travel_class} did not load."
            )

        return panel_text

    @staticmethod
    def _text_if_visible(locator: Locator) -> str:
        if locator.count() == 0 or not locator.first.is_visible():
            return ""
        return locator.first.inner_text()
