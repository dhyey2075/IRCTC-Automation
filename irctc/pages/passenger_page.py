from __future__ import annotations

import re

from playwright.sync_api import Locator, TimeoutError as PlaywrightTimeoutError

from irctc.exceptions import MasterListLoadError, PassengerNotFoundError
from irctc.models import PassengerSelection
from irctc.pages.base_page import BasePage
from irctc.utils.passenger_match import find_best_passenger_match


class PassengerPage(BasePage):
    """Selects passengers from the IRCTC 'Add existing passenger' dialog."""

    MODAL = ".ep-container, .ui-dialog:has(.ep-container)"
    PASSENGER_ROW = ".ep-passenger-row"
    PASSENGER_NAME = ".ep-passenger-name"
    CHECKBOX_BOX = ".ui-chkbox-box"
    ADD_BUTTON = "button.ep-add-btn"
    EXISTING_PASSENGER_BUTTON = "button.btn-existing"
    CALCULATE_FARE = re.compile(r"calculate fare", re.I)

    def select_from_master_list(
        self,
        requested_names: list[str],
    ) -> list[PassengerSelection]:
        self.wait_for_booking_page()
        self.open_existing_passengers_modal()
        modal = self._get_visible_modal()

        master_passengers = self._collect_master_passengers(modal)
        if not master_passengers:
            raise MasterListLoadError(
                "Passenger master list is empty or could not be read."
            )

        available_names = list(master_passengers.keys())
        used_names: set[str] = set()
        selections: list[PassengerSelection] = []

        for requested_name in requested_names:
            remaining_names = [
                name for name in available_names if name not in used_names
            ]
            try:
                matched_name, score = find_best_passenger_match(
                    requested_name,
                    remaining_names,
                )
            except ValueError as exc:
                raise PassengerNotFoundError(str(exc)) from exc

            row = master_passengers[matched_name]
            self._select_passenger_row(row)
            used_names.add(matched_name)

            selection = PassengerSelection(
                requested_name=requested_name,
                matched_name=matched_name,
                score=score,
            )
            selections.append(selection)
            print(
                f"Passenger match: {requested_name!r} -> {matched_name!r} "
                f"(score {score:.2f})"
            )

        self._click_add(modal)
        return selections

    def wait_for_booking_page(self) -> None:
        self.page.wait_for_load_state("domcontentloaded")
        try:
            self.page.wait_for_load_state("networkidle", timeout=15000)
        except PlaywrightTimeoutError:
            pass

        self.page.locator(self.EXISTING_PASSENGER_BUTTON).wait_for(
            state="visible",
            timeout=30000,
        )

    def open_existing_passengers_modal(self) -> None:
        if self._is_modal_open():
            print("Existing passenger modal is already open.")
            return

        print("Clicking + Existing Passenger...")
        button = self.page.locator(self.EXISTING_PASSENGER_BUTTON)
        button.wait_for(state="visible", timeout=20000)
        button.scroll_into_view_if_needed()

        try:
            button.click(timeout=5000)
        except Exception:
            button.click(force=True)

        modal = self._get_visible_modal()
        self._wait_for_modal_rows(modal)
        print("Existing passenger modal opened.")

    def click_calculate_fare(self) -> None:
        fare_button = self.page.get_by_role("button", name=self.CALCULATE_FARE)
        if fare_button.count() == 0:
            fare_button = self.page.locator(
                "button:has-text('Calculate Fare'), "
                "input[type='button'][value*='Calculate Fare'], "
                "input[type='submit'][value*='Calculate Fare']"
            )

        if fare_button.count() == 0:
            raise MasterListLoadError("Calculate Fare button was not found.")

        target = fare_button.first
        target.wait_for(state="visible", timeout=15000)
        target.scroll_into_view_if_needed()
        target.click()

    def _is_modal_open(self) -> bool:
        modal = self.page.locator(self.MODAL)
        return modal.count() > 0 and modal.first.is_visible()

    def _get_visible_modal(self) -> Locator:
        modal = self.page.locator(self.MODAL)
        modal.first.wait_for(state="visible", timeout=20000)
        return modal.first

    def _wait_for_modal_rows(self, modal: Locator) -> None:
        modal.locator(self.PASSENGER_ROW).first.wait_for(state="visible", timeout=20000)

    def _collect_master_passengers(self, modal: Locator) -> dict[str, Locator]:
        rows = modal.locator(self.PASSENGER_ROW)
        passengers: dict[str, Locator] = {}

        for index in range(rows.count()):
            row = rows.nth(index)
            if not row.is_visible():
                continue

            name = self._extract_passenger_name(row)
            if name:
                passengers[name] = row

        return passengers

    def _extract_passenger_name(self, row: Locator) -> str:
        name_locator = row.locator(self.PASSENGER_NAME)
        if name_locator.count() == 0:
            return ""

        name = " ".join(name_locator.first.inner_text().split())
        return name.strip()

    def _select_passenger_row(self, row: Locator) -> None:
        checkbox_box = row.locator(self.CHECKBOX_BOX).first
        checkbox_box.wait_for(state="visible")

        if self._is_checkbox_checked(checkbox_box):
            return

        checkbox_box.click()
        self.page.wait_for_timeout(200)

        if not self._is_checkbox_checked(checkbox_box):
            row.locator("input[type='checkbox']").first.click(force=True)

    @staticmethod
    def _is_checkbox_checked(checkbox_box: Locator) -> bool:
        aria_checked = checkbox_box.get_attribute("aria-checked")
        if aria_checked == "true":
            return True

        class_name = checkbox_box.get_attribute("class") or ""
        return "ui-state-active" in class_name

    def _click_add(self, modal: Locator) -> None:
        add_button = modal.locator(self.ADD_BUTTON)
        add_button.wait_for(state="visible")
        add_button.scroll_into_view_if_needed()
        add_button.click()

        try:
            modal.wait_for(state="hidden", timeout=15000)
        except PlaywrightTimeoutError:
            self.page.locator(self.MODAL).first.wait_for(state="hidden", timeout=15000)
