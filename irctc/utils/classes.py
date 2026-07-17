from __future__ import annotations

import re


CLASS_ALIASES: dict[str, str] = {
    "SL": "SL",
    "2S": "2S",
    "CC": "CC",
    "EC": "EC",
    "3E": "3E",
    "3A": "3A",
    "3AC": "3A",
    "2A": "2A",
    "2AC": "2A",
    "1A": "1A",
    "1AC": "1A",
}

VALID_CLASSES = sorted(set(CLASS_ALIASES.values()))


def normalize_travel_class(value: str) -> str:
    cleaned = value.strip().upper().replace(" ", "")
    if cleaned not in CLASS_ALIASES:
        options = ", ".join(VALID_CLASSES)
        raise ValueError(
            f"Invalid class {value!r}. Use one of: {options} "
            "(aliases like 3AC, 2AC, 1AC also work)."
        )
    return CLASS_ALIASES[cleaned]


def normalize_train_number(value: str) -> str:
    cleaned = re.sub(r"\D", "", value.strip())
    if not cleaned:
        raise ValueError("Train number must contain digits.")
    return cleaned
