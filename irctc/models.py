from __future__ import annotations

from dataclasses import dataclass


@dataclass(frozen=True)
class PassengerSelection:
    requested_name: str
    matched_name: str
    score: float


@dataclass(frozen=True)
class AvailabilityResult:
    train_number: str
    train_name: str
    travel_class: str
    status: str
    details: str
    is_bookable: bool
    message: str
