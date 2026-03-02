from __future__ import annotations

import re
import unicodedata
from dataclasses import dataclass
from difflib import SequenceMatcher
from functools import cache

from .data import CropNameRecord, load_crop_names
from .types import BrpCropCode


@dataclass(frozen=True)
class CropNameMatch:
    crop_code: BrpCropCode
    crop_name_en: str
    crop_name_nl: str
    score: float


def _normalize_crop_name(value: str) -> str:
    value = unicodedata.normalize("NFKD", value)
    value = value.encode("ascii", "ignore").decode("ascii").lower()
    value = value.replace("&", " and ")
    value = re.sub(r"[^a-z0-9]+", " ", value)
    tokens = [_normalize_token(token) for token in value.split() if token]
    return " ".join(tokens)


def _normalize_token(value: str) -> str:
    if value.endswith("ies") and len(value) > 4:
        return value[:-3] + "y"
    if value.endswith("es") and len(value) > 4:
        return value[:-2]
    if value.endswith("s") and len(value) > 4:
        return value[:-1]
    return value


def _candidate_score(query: str, candidate: str) -> float:
    query_tokens = query.split()
    candidate_tokens = candidate.split()
    token_query = " ".join(sorted(query_tokens))
    token_candidate = " ".join(sorted(candidate_tokens))
    overlap = len(set(query_tokens) & set(candidate_tokens)) / max(len(set(query_tokens)), len(set(candidate_tokens)))
    score = max(
        SequenceMatcher(a=query, b=candidate).ratio(),
        SequenceMatcher(a=token_query, b=token_candidate).ratio(),
        overlap,
    )
    if query == candidate:
        return 1.0
    if set(query_tokens) <= set(candidate_tokens) or set(candidate_tokens) <= set(query_tokens):
        score = max(score, 0.92)
    if query in candidate or candidate in query:
        score = max(score, min(len(query), len(candidate)) / max(len(query), len(candidate)))
    return score


@cache
def _english_crop_name_index() -> tuple[tuple[str, CropNameRecord], ...]:
    return tuple((_normalize_crop_name(record.name_en), record) for record in load_crop_names().values())


def find_crop_code_by_english_name(crop_name_en: str, minimum_score: float = 0.6) -> CropNameMatch:
    assert crop_name_en.strip(), "English crop name query must not be empty."
    assert 0.0 <= minimum_score <= 1.0
    query = _normalize_crop_name(crop_name_en)
    best_record: CropNameRecord | None = None
    best_score = -1.0
    for normalized_name, record in _english_crop_name_index():
        score = _candidate_score(query, normalized_name)
        if score > best_score:
            best_record = record
            best_score = score
    assert best_record is not None and best_score >= minimum_score, "No close English crop name match found."
    return CropNameMatch(
        crop_code=best_record.code,
        crop_name_en=best_record.name_en,
        crop_name_nl=best_record.name_nl,
        score=best_score,
    )


__all__ = ["CropNameMatch", "find_crop_code_by_english_name"]
