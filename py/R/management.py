from __future__ import annotations

from .state_shared import raise_not_implemented


def calc_management(*_: object, **__: object) -> float:
    raise_not_implemented("Skipped for now: management inputs are hard to come by.")


def calc_man_ess(*_: object, **__: object) -> float:
    raise_not_implemented("Skipped for now: management inputs are hard to come by.")


def ind_management(*_: object, **__: object) -> float:
    raise_not_implemented("Skipped for now: management inputs are hard to come by.")


def ind_man_ess(*_: object, **__: object) -> float:
    raise_not_implemented("Skipped for now: management inputs are hard to come by.")
