from __future__ import annotations

from .shared import raise_not_implemented


def calc_workability(*_: object, **__: object) -> float:
    raise_not_implemented("Skipped for now: depends on crop lookup and soil classes.")


def ind_workability(*_: object, **__: object) -> float:
    raise_not_implemented("Skipped for now: depends on crop lookup and soil classes.")
