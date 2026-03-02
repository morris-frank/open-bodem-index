from __future__ import annotations

from .state_shared import raise_not_implemented


def calc_slv(*_: object, **__: object) -> float:
    raise_not_implemented("Skipped for now: needs extra nutrient and crop inputs.")


def calc_sbal_arable(*_: object, **__: object) -> float:
    raise_not_implemented("Skipped for now: needs extra nutrient and crop inputs.")


def ind_sulfur(*_: object, **__: object) -> float:
    raise_not_implemented("Skipped for now: needs extra nutrient and crop inputs.")


def ind_sulpher(*_: object, **__: object) -> float:
    raise_not_implemented("Skipped for now: needs extra nutrient and crop inputs.")
