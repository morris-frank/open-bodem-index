from __future__ import annotations

from .shared import raise_not_implemented


def calc_potassium_availability(*_: object, **__: object) -> float:
    raise_not_implemented("Skipped for now: needs crop lookup and a larger nutrient panel.")


def ind_potassium(*_: object, **__: object) -> float:
    raise_not_implemented("Skipped for now: needs crop lookup and a larger nutrient panel.")
