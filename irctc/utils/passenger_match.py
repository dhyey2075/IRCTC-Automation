from __future__ import annotations

import re
from difflib import SequenceMatcher


def normalize_name(name: str) -> str:
    cleaned = re.sub(r"[^A-Za-z\s]", " ", name)
    return " ".join(cleaned.upper().split())


def _token_overlap_score(requested_norm: str, candidate_norm: str) -> float:
    requested_tokens = set(requested_norm.split())
    candidate_tokens = set(candidate_norm.split())
    if not requested_tokens or not candidate_tokens:
        return 0.0

    overlap = requested_tokens & candidate_tokens
    if not overlap:
        return 0.0

    return len(overlap) / len(requested_tokens)


def match_score(requested: str, candidate: str) -> float:
    requested_norm = normalize_name(requested)
    candidate_norm = normalize_name(candidate)

    if not requested_norm or not candidate_norm:
        return 0.0

    if requested_norm == candidate_norm:
        return 1.0

    if requested_norm in candidate_norm or candidate_norm in requested_norm:
        return 0.95

    token_score = _token_overlap_score(requested_norm, candidate_norm)
    sequence_score = SequenceMatcher(None, requested_norm, candidate_norm).ratio()
    return max(token_score, sequence_score)


def find_best_passenger_match(
    requested_name: str,
    master_names: list[str],
    *,
    minimum_score: float = 0.55,
) -> tuple[str, float]:
    if not master_names:
        raise ValueError("Master passenger list is empty.")

    best_name = master_names[0]
    best_score = -1.0

    for candidate in master_names:
        score = match_score(requested_name, candidate)
        if score > best_score:
            best_name = candidate
            best_score = score

    if best_score < minimum_score:
        raise ValueError(
            f"No close match found for {requested_name!r}. "
            f"Best candidate was {best_name!r} (score {best_score:.2f})."
        )

    return best_name, best_score
