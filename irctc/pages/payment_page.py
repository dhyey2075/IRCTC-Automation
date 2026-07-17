from __future__ import annotations

import re

from playwright.sync_api import Locator, TimeoutError as PlaywrightTimeoutError

from irctc.exceptions import PaymentPageError
from irctc.pages.base_page import BasePage


class PaymentPage(BasePage):
    """Handles IRCTC payment method selection."""

    UPI_OPTION = ".payment-option"
    CONTINUE_BUTTON = "button.btn-payment"

    def proceed_with_bhim_upi(self) -> None:
        self.wait_for_page()
        self.select_bhim_upi()
        self.click_continue_to_payment()

    def wait_for_page(self) -> None:
        self.page.wait_for_load_state("domcontentloaded")
        try:
            self.page.wait_for_load_state("networkidle", timeout=15000)
        except PlaywrightTimeoutError:
            pass

        self.page.locator(self.CONTINUE_BUTTON).wait_for(state="visible", timeout=30000)

    def select_bhim_upi(self) -> None:
        print("Selecting BHIM/UPI payment option...")
        option = self.page.locator(self.UPI_OPTION).filter(
            has_text=re.compile(r"BHIM/UPI", re.I)
        )

        if option.count() == 0:
            raise PaymentPageError("BHIM/UPI payment option was not found.")

        target = option.first
        target.wait_for(state="visible")
        target.scroll_into_view_if_needed()

        label = target.locator(".payment-label")
        if label.count() > 0:
            label.first.click()
        else:
            target.click()

        self.page.wait_for_timeout(300)

        radio_box = target.locator(".ui-radiobutton-box").first
        if radio_box.count() > 0 and not self._is_radio_selected(radio_box):
            try:
                radio_box.click(timeout=3000)
            except Exception:
                radio_box.click(force=True)

        if radio_box.count() > 0 and not self._is_radio_selected(radio_box):
            raise PaymentPageError(
                "BHIM/UPI option could not be selected. It may be disabled."
            )

        print("BHIM/UPI selected.")

    def click_continue_to_payment(self) -> None:
        print("Clicking Continue To Payment...")
        button = self.page.locator(self.CONTINUE_BUTTON)
        if button.count() == 0:
            button = self.page.get_by_role(
                "button",
                name=re.compile(r"continue to payment", re.I),
            )

        if button.count() == 0:
            raise PaymentPageError("Continue To Payment button was not found.")

        target = button.first
        target.wait_for(state="visible")
        target.scroll_into_view_if_needed()

        try:
            target.click(timeout=5000)
        except Exception:
            target.click(force=True)

        print("Continue To Payment clicked.")

    @staticmethod
    def _is_radio_selected(radio_box: Locator) -> bool:
        aria_checked = radio_box.get_attribute("aria-checked")
        if aria_checked == "true":
            return True

        class_name = radio_box.get_attribute("class") or ""
        return "ui-state-active" in class_name
