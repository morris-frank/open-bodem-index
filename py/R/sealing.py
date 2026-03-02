from __future__ import annotations

from .data import crop_record
from .state_shared import evaluate_logistic, interp_clamped
from .types import BrpCropCode, ClayPct, OrganicMatterPct


def calc_sealing_risk(organic_matter_pct: OrganicMatterPct, clay_pct: ClayPct) -> float:
    assert 0.0 <= organic_matter_pct <= 100.0
    assert 0.0 <= clay_pct <= 100.0
    clay_points = (4.0, 6.0, 9.0, 10.0, 17.0, 25.0, 30.0, 100.0)
    base_points = (7.0, 6.0, 3.0, 2.0, 4.0, 8.0, 9.0, 10.0)
    om_corr_points = (0.4, 0.6, 0.8, 1.0, 0.7, 0.4, 0.3, 0.0)
    base_value = interp_clamped(clay_pct, clay_points, base_points)
    om_correction = interp_clamped(clay_pct, clay_points, om_corr_points)
    return min(10.0, base_value + om_correction * organic_matter_pct)


def ind_sealing(sealing_risk: float, crop_code: BrpCropCode) -> float:
    assert 0.0 <= sealing_risk <= 50.0
    if crop_record(crop_code).sealing_group == "gras":
        return 1.0
    return evaluate_logistic(sealing_risk, 0.71, 4.0, 0.94)


__all__ = ["calc_sealing_risk", "ind_sealing"]
