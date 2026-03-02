from __future__ import annotations

from .state_shared import raise_not_implemented


def calc_nleach(*_: object, **__: object) -> float:
    raise_not_implemented("Skipped for now: depends on Dutch leaching tables.")


def ind_nretention(*_: object, **__: object) -> float:
    raise_not_implemented("Skipped for now: depends on Dutch leaching tables.")
