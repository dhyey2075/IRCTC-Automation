from __future__ import annotations

import re


class IRCTCBookingError(Exception):
    """Base error for user-facing booking failures."""


class TrainNotFoundError(IRCTCBookingError):
    """Raised when the requested train is not in search results."""


class ClassNotAvailableError(IRCTCBookingError):
    """Raised when the requested class is not offered on the train."""


class AvailabilityReadError(IRCTCBookingError):
    """Raised when ticket status cannot be determined."""


class BookingActionError(IRCTCBookingError):
    """Raised when booking cannot be started despite available tickets."""


_AVAILABILITY_PATTERNS: tuple[tuple[str, re.Pattern[str], bool], ...] = (
    ("NOT AVAILABLE", re.compile(r"NOT\s+AVAILABLE|REGRET|TRAIN\s+DEPARTED", re.I), False),
    ("WL", re.compile(r"\b(?:GNWL|PQWL|RLWL|WL)\b[^A-Z0-9]{0,3}(\d+)?", re.I), False),
    ("RAC", re.compile(r"\bRAC\b[^A-Z0-9]{0,3}(\d+)?", re.I), False),
    ("AVL", re.compile(r"\b(?:AVL|AVAILABLE)\b[^A-Z0-9]{0,3}(\d+)?", re.I), True),
)


def parse_availability_status(text: str) -> tuple[str, str, bool]:
    compact = " ".join(text.split())

    for label, pattern, bookable in _AVAILABILITY_PATTERNS:
        match = pattern.search(compact)
        if not match:
            continue

        detail = match.group(0).strip()
        if match.lastindex and match.group(1):
            detail = f"{label} {match.group(1)}"
        return label, detail, bookable

    raise AvailabilityReadError(
        "Could not determine ticket status from the availability panel."
    )
