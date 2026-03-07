from __future__ import annotations

from .state_shared import evaluate_logistic
from .types import GenericScore, OrganicMatterPct


def ind_resistance(organic_matter_pct: OrganicMatterPct) -> GenericScore:
    assert 0.0 <= organic_matter_pct <= 100.0
    return evaluate_logistic(organic_matter_pct, growth_rate=1.2, midpoint=1.7, shape=0.4)


__all__ = ["ind_resistance"]
