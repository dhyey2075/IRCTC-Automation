from __future__ import annotations

import sys

from irctc.browser import browser_page
from irctc.config import get_settings
from irctc.exceptions import IRCTCBookingError
from irctc.flows.booking_flow import BookingFlow
from irctc.utils.prompts import prompt_booking_details


def _print_connect_instructions() -> None:
    print(
        "\nConnect mode:\n"
        "  1. Run: ./scripts/start-chrome.sh\n"
        "  2. Log in to IRCTC in that Chrome window (if not already)\n"
        "  3. Come back here and continue\n"
    )


def main() -> int:
    settings = get_settings()
    booking = prompt_booking_details()

    if settings.browser_mode == "connect":
        _print_connect_instructions()
        input("Press Enter when Chrome is open and you are logged in to IRCTC...")

    try:
        with browser_page(settings) as page:
            BookingFlow(page, settings, booking).run()
            page.wait_for_timeout(3000)
    except IRCTCBookingError as exc:
        print(f"\nBooking stopped: {exc}")
        return 1

    return 0


if __name__ == "__main__":
    sys.exit(main())
