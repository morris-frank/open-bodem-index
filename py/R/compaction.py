from __future__ import annotations

from .shared import CompactionRiskText


def ind_compaction(compaction_risk: CompactionRiskText) -> float:
    normalized = str(compaction_risk).lower()
    allowed = {
        "bebouwing en infrastructuur",
        "groot",
        "zeer groot",
        "matig",
        "water",
        "glastuinbouw, niet beoordeeld",
        "beperkt door veenlagen",
        "van nature dicht",
        "beperkt",
        "zeer beperkt",
    }
    assert normalized in allowed
    if "bebouwing" in normalized or "water" in normalized or "glastuinbouw" in normalized:
        return 1.0
    if "zeer beperkt" in normalized:
        return 1.0
    if normalized.startswith("beperkt"):
        return 0.8
    if "matig" in normalized:
        return 0.6
    if normalized.startswith("groot"):
        return 0.4
    return 0.2


__all__ = ["ind_compaction"]
