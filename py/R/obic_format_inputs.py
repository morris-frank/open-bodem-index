from __future__ import annotations

from .state_shared import raise_not_implemented
from .types import CompactionRiskText


_COMPACTION_MAP = {
    "1": "Zeer beperkt",
    "2": "Beperkt",
    "3": "Matig",
    "4": "Groot",
    "5": "Zeer groot",
    "10": "Beperkt door veenlagen",
    "11": "Van nature dicht",
    "401": "Glastuinbouw, niet beoordeeld",
    "901": "Bebouwing en infrastructuur",
    "902": "Water",
}


def format_soilcompaction(compaction_risk: int | str) -> CompactionRiskText:
    value = str(compaction_risk)
    allowed = set(_COMPACTION_MAP) | set(_COMPACTION_MAP.values())
    assert value in allowed
    return CompactionRiskText(_COMPACTION_MAP.get(value, value))


def format_aer(*_: object, **__: object) -> str:
    raise_not_implemented("Skipped for now: location-specific Dutch region code.")


__all__ = ["format_soilcompaction", "format_aer"]
