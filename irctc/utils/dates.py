from __future__ import annotations

from datetime import date, datetime


DATE_FORMATS = (
    "%d-%m-%Y",
    "%d/%m/%Y",
    "%Y-%m-%d",
    "%d %b %Y",
    "%d %B %Y",
)


def parse_travel_date(value: str) -> date:
    cleaned = value.strip()
    for fmt in DATE_FORMATS:
        try:
            return datetime.strptime(cleaned, fmt).date()
        except ValueError:
            continue

    raise ValueError(
        "Invalid IRCTC_DATE format. Use one of: DD-MM-YYYY, DD/MM/YYYY, "
        "YYYY-MM-DD, 'DD Mon YYYY'."
    )
