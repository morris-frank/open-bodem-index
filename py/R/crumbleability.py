from __future__ import annotations

from .data import crop_record, load_eval_crumbleability
from .state_shared import interp_clamped
from .types import BrpCropCode, ClayPct, OrganicMatterPct, PhCaCl2


def calc_crumbleability(
    organic_matter_pct: OrganicMatterPct,
    clay_pct: ClayPct,
    ph_cacl2: PhCaCl2,
) -> float:
    assert 0.0 <= organic_matter_pct <= 100.0
    assert 0.0 <= clay_pct <= 100.0
    assert 0.0 <= ph_cacl2 <= 14.0
    clay_points = (4.0, 10.0, 17.0, 24.0, 30.0, 40.0, 100.0)
    base_points = (10.0, 9.0, 8.0, 6.5, 5.0, 3.5, 1.0)
    om_corr_points = (0.0, 0.06, 0.09, 0.12, 0.25, 0.35, 0.46)
    ph_corr_points = (0.0, 0.0, 0.15, 0.3, 0.7, 1.0, 1.5)
    base_value = interp_clamped(clay_pct, clay_points, base_points)
    om_correction = interp_clamped(clay_pct, clay_points, om_corr_points)
    ph_correction = 0.0 if ph_cacl2 >= 7.0 else interp_clamped(clay_pct, clay_points, ph_corr_points)
    value = base_value + om_correction * organic_matter_pct - ph_correction * max(0.0, 7.0 - ph_cacl2)
    return min(10.0, max(1.0, value))


def ind_crumbleability(crumbleability_index: float, crop_code: BrpCropCode) -> float:
    assert 0.0 <= crumbleability_index <= 20.0
    crop_group = crop_record(crop_code).crumbleability_group
    window = load_eval_crumbleability()[crop_group]
    if crumbleability_index >= window.lower:
        value = 0.5 + 0.5 * (crumbleability_index - window.lower) / (window.upper - window.lower)
    else:
        value = 0.5 * crumbleability_index / window.lower
    return max(0.0, min(1.0, value))


__all__ = ["calc_crumbleability", "ind_crumbleability"]
