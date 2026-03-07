from __future__ import annotations

from .state_shared import raise_not_implemented


def calc_bcs(*_: object, **__: object) -> float:
    raise_not_implemented("Skipped for now: aggregate score depends on many other indicators.")


def ind_bcs(*_: object, **__: object) -> float:
    raise_not_implemented("Skipped for now: aggregate score depends on many other indicators.")
