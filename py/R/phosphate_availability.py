from __future__ import annotations

from math import log

from .shared import CropGroup, GenericScore, PAlMgP2O5Per100G, PCaCl2MgPPerL, PWaterMgP2O5PerL, PhosphateIndex, evaluate_logistic


def calc_phosphate_availability(
    crop_group: CropGroup,
    p_al_mg_p2o5_per_100g: PAlMgP2O5Per100G | None = None,
    p_cacl2_mg_p_per_l: PCaCl2MgPPerL | None = None,
    p_water_mg_p2o5_per_l: PWaterMgP2O5PerL | None = None,
) -> PhosphateIndex:
    assert crop_group in {"arable", "grass", "maize", "nature"}
    if crop_group in {"grass", "maize"}:
        assert p_al_mg_p2o5_per_100g is not None
        assert p_cacl2_mg_p_per_l is not None
        assert 1.0 <= p_al_mg_p2o5_per_100g <= 250.0
        assert 0.1 <= p_cacl2_mg_p_per_l <= 100.0
    if crop_group == "arable":
        assert p_water_mg_p2o5_per_l is not None
        assert 1.0 <= p_water_mg_p2o5_per_l <= 250.0
    if crop_group == "grass":
        value = log(p_cacl2_mg_p_per_l) * (-0.0114 * p_al_mg_p2o5_per_100g + 2.5) + 0.0251 * p_cacl2_mg_p_per_l + 2.0
        return max(0.0, value)
    if crop_group == "maize":
        return p_cacl2_mg_p_per_l + 0.05 * (p_al_mg_p2o5_per_100g / p_cacl2_mg_p_per_l)
    if crop_group == "arable":
        return p_water_mg_p2o5_per_l * 0.1
    return 0.0


def ind_phosphate_availability(phosphate_index: PhosphateIndex) -> GenericScore:
    assert 0.0 <= phosphate_index <= 100.0
    return evaluate_logistic(phosphate_index, growth_rate=1.3, midpoint=1.3, shape=0.35)


__all__ = ["calc_phosphate_availability", "ind_phosphate_availability"]
