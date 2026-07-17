from __future__ import annotations

import re

from irctc.pages.base_page import BasePage


class LoginPage(BasePage):
    """Page object for the IRCTC login modal."""

    USERNAME_INPUT = "#username"
    PASSWORD_INPUT = "#password"
    LOGIN_FORM = "form:has(#username)"
    SUBMIT_BUTTON = 'form:has(#username) button[type="submit"].btn-action.btn-login'
    HEADER_LOGIN_BUTTON = "header .navbar-actions button.btn-login, header button.btn-login"

    def is_logged_in(self) -> bool:
        login_button = self.page.locator(self.HEADER_LOGIN_BUTTON)
        return login_button.count() == 0 or not login_button.is_visible()

    def wait_for_form(self) -> None:
        self.page.locator(self.USERNAME_INPUT).wait_for(state="visible")
        self.page.locator(self.PASSWORD_INPUT).wait_for(state="visible")

    def wait_for_modal_close(self) -> None:
        self.page.locator(self.USERNAME_INPUT).wait_for(state="hidden")

    def wait_for_logged_in(self) -> None:
        self.page.locator(self.HEADER_LOGIN_BUTTON).wait_for(state="hidden")

    def enter_username(self, username: str) -> None:
        username_input = self.page.locator(self.USERNAME_INPUT)
        username_input.click()
        username_input.fill(username)

    def enter_password(self, password: str) -> None:
        password_input = self.page.locator(self.PASSWORD_INPUT)
        password_input.click()
        password_input.fill(password)

    def submit(self) -> None:
        login_form = self.page.locator(self.LOGIN_FORM)
        submit_button = login_form.locator('button[type="submit"].btn-action.btn-login')

        if submit_button.count() == 0:
            submit_button = login_form.get_by_role(
                "button",
                name=re.compile(r"^LOGIN$", re.I),
            )

        submit_button.first.wait_for(state="visible")
        submit_button.first.scroll_into_view_if_needed()

        try:
            submit_button.first.click(timeout=5000)
            return
        except Exception:
            pass

        submit_button.first.click(force=True)

    def login(self, username: str, password: str) -> None:
        self.enter_username(username)
        self.enter_password(password)
        self.page.wait_for_timeout(300)
        self.submit()

    def login_manual(self) -> None:
        print("\nLog in manually in the Chrome window.")
        input("Press Enter once you are logged in...")
        if not self.is_logged_in():
            self.wait_for_logged_in()
