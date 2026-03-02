from __future__ import annotations

from .state_shared import raise_not_implemented


def add_management(*_: object, **__: object) -> None:
    raise_not_implemented("Skipped for now: management defaults are hard to generalize.")
