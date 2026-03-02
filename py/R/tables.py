from __future__ import annotations

from .state_shared import raise_not_implemented


def skipped_for_now() -> None:
    raise_not_implemented("Skipped for now: table loaders are location-specific.")
