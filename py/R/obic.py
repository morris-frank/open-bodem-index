from __future__ import annotations

from .state_shared import raise_not_implemented


def obic_field(*_: object, **__: object) -> dict[str, float]:
    raise_not_implemented("Skipped for now: aggregate workflow depends on many other indicators.")


def obic_field_dt(*_: object, **__: object) -> list[dict[str, float]]:
    raise_not_implemented("Skipped for now: aggregate workflow depends on many other indicators.")


def obic_farm(*_: object, **__: object) -> dict[str, float]:
    raise_not_implemented("Skipped for now: aggregate workflow depends on many other indicators.")
