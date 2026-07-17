from __future__ import annotations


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


class PassengerNotFoundError(IRCTCBookingError):
    """Raised when a requested passenger cannot be matched in the master list."""


class MasterListLoadError(IRCTCBookingError):
    """Raised when the passenger master list cannot be loaded."""


class PaymentPageError(IRCTCBookingError):
    """Raised when payment selection or continuation fails."""
