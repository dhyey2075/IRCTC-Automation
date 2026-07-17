from __future__ import annotations

from playwright.sync_api import Page, TimeoutError as PlaywrightTimeoutError

from irctc.config import Settings
from irctc.exceptions import IRCTCBookingError
from irctc.models import AvailabilityResult
from irctc.pages.availability_page import AvailabilityPage
from irctc.pages.login_page import LoginPage
from irctc.pages.passenger_page import PassengerPage
from irctc.pages.payment_page import PaymentPage
from irctc.pages.train_results_page import TrainResultsPage
from irctc.pages.train_search_page import TrainSearchPage
from irctc.utils.prompts import BookingDetails


class BookingFlow:
    """Searches trains, checks availability, and books when tickets are available."""

    def __init__(
        self,
        page: Page,
        settings: Settings,
        booking: BookingDetails,
    ) -> None:
        self._settings = settings
        self._booking = booking
        self._page = page
        self._train_search_page = TrainSearchPage(page)
        self._train_results_page = TrainResultsPage(page)
        self._availability_page = AvailabilityPage(page)
        self._passenger_page = PassengerPage(page)
        self._payment_page = PaymentPage(page)
        self._login_page = LoginPage(page)

    def run(self) -> AvailabilityResult | None:
        try:
            return self._execute()
        except PlaywrightTimeoutError as exc:
            raise IRCTCBookingError(
                "The page took too long to respond. Please retry."
            ) from exc

    def _execute(self) -> AvailabilityResult:
        self._train_search_page.open(self._settings.base_url)
        self._login()
        self._train_search_page.fill_journey(
            source=self._booking.source,
            destination=self._booking.destination,
            travel_date=self._booking.travel_date,
        )
        self._train_search_page.click_search_trains()
        self._train_results_page.wait_for_results()

        container = self._train_results_page.open_availability(
            train_number=self._booking.train_number,
            travel_class=self._booking.travel_class,
        )
        train_name = container.locator(".train-name").inner_text().strip()

        result = self._availability_page.check_class(
            container=container,
            train_number=self._booking.train_number,
            train_name=train_name,
            travel_class=self._booking.travel_class,
        )

        print(f"\n{result.message}")

        if result.is_bookable:
            print("Tickets are available. Proceeding to booking...")
            self._availability_page.proceed_to_booking(container)
            self._page.wait_for_load_state("domcontentloaded")
            self._passenger_page.select_from_master_list(
                list(self._booking.passenger_names)
            )
            self._passenger_page.click_calculate_fare()
            self._page.wait_for_load_state("domcontentloaded")
            self._payment_page.proceed_with_bhim_upi()
            print("Passengers added, fare calculated, and payment step completed.")
        elif result.status == "WL":
            print("Tickets are waitlisted. Booking was not started.")
        else:
            print("Tickets are not available for booking.")

        return result

    def _login(self) -> None:
        if self._login_page.is_logged_in():
            print("Already logged in — skipping login.")
            return

        self._train_search_page.click_login()

        if self._settings.manual_login:
            self._login_page.login_manual()
            return

        self._login_page.wait_for_form()
        self._login_page.login(
            username=self._settings.username,
            password=self._settings.password,
        )
        self._login_page.wait_for_modal_close()
