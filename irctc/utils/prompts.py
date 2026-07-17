from __future__ import annotations

from dataclasses import dataclass
from datetime import date

from irctc.utils.classes import normalize_train_number, normalize_travel_class
from irctc.utils.dates import parse_travel_date


@dataclass(frozen=True)
class BookingDetails:
    source: str
    destination: str
    travel_date: date
    train_number: str
    travel_class: str
    passenger_names: tuple[str, ...]


def _prompt_non_empty(label: str) -> str:
    while True:
        value = input(f"{label}: ").strip()
        if value:
            return value
        print("This field is required.")


def _prompt_passenger_names() -> tuple[str, ...]:
    while True:
        count_raw = _prompt_non_empty("Number of passengers")
        try:
            count = int(count_raw)
            if count < 1:
                raise ValueError
            break
        except ValueError:
            print("Enter a whole number greater than 0.")

    names: list[str] = []
    for index in range(1, count + 1):
        names.append(_prompt_non_empty(f"Passenger {index} name"))

    return tuple(names)


def prompt_booking_details() -> BookingDetails:
    print("\nEnter booking details:")

    source = _prompt_non_empty("Source station (code or name, e.g. BH)")
    destination = _prompt_non_empty("Destination station (code or name, e.g. ADI)")

    while True:
        travel_date_raw = _prompt_non_empty("Travel date (DD-MM-YYYY)")
        try:
            travel_date = parse_travel_date(travel_date_raw)
            break
        except ValueError as exc:
            print(f"Invalid date: {exc}")

    while True:
        train_number_raw = _prompt_non_empty("Train number (e.g. 22927)")
        try:
            train_number = normalize_train_number(train_number_raw)
            break
        except ValueError as exc:
            print(f"Invalid train number: {exc}")

    while True:
        travel_class_raw = _prompt_non_empty("Class (SL, 3AC, 2AC, 1A, CC, etc.)")
        try:
            travel_class = normalize_travel_class(travel_class_raw)
            break
        except ValueError as exc:
            print(f"Invalid class: {exc}")

    passenger_names = _prompt_passenger_names()

    return BookingDetails(
        source=source,
        destination=destination,
        travel_date=travel_date,
        train_number=train_number,
        travel_class=travel_class,
        passenger_names=passenger_names,
    )


JourneyDetails = BookingDetails
prompt_journey_details = prompt_booking_details
