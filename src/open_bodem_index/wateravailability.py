from __future__ import annotations

from .state_shared import evaluate_logistic, raise_not_implemented
from .types import GenericScore, WaterStressPct


def calc_waterstressindex(*_: object, **__: object) -> float:
    raise_not_implemented("Skipped for now: depends on Dutch HELP and groundwater codes.")


def ind_waterstressindex(water_stress_pct: WaterStressPct) -> GenericScore:
    assert 0.0 <= water_stress_pct <= 100.0
    return GenericScore(evaluate_logistic(water_stress_pct / 100.0, 20.0, 0.18, 0.78, increasing=False))
