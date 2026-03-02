from __future__ import annotations

from .state_shared import raise_not_implemented


def obic_evalmeasure(*_: object, **__: object) -> dict[str, float]:
    raise_not_implemented("Skipped for now: recommendation logic is lower priority.")


def obic_recommendations(*_: object, **__: object) -> list[dict[str, str]]:
    raise_not_implemented("Skipped for now: recommendation logic is lower priority.")


def obic_recommendations_bkp(*_: object, **__: object) -> list[dict[str, str]]:
    raise_not_implemented("Skipped for now: recommendation logic is lower priority.")
