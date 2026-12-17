from __future__ import annotations

from math import log

from .data import crop_record
from .state_shared import evaluate_logistic
from .types import (
    BrpCropCode,
    CropPhosphorusCode,
    GenericScore,
    PAlMgP2O5Per100G,
    PCaCl2MgPPerL,
    PhosphateIndex,
    PWaterMgP2O5PerL,
)


def calc_phosphate_availability(
    crop_code: BrpCropCode,
    p_al_mg_p2o5_per_100g: PAlMgP2O5Per100G | None = None,
    p_cacl2_mg_p_per_l: PCaCl2MgPPerL | None = None,
    p_water_mg_p2o5_per_l: PWaterMgP2O5PerL | None = None,
) -> PhosphateIndex:
    crop_group = crop_record(crop_code).phosphate_group
    assert isinstance(crop_group, CropPhosphorusCode)
    if crop_group in {CropPhosphorusCode.GRASS, CropPhosphorusCode.MAIZE}:
        assert p_al_mg_p2o5_per_100g is not None
        assert p_cacl2_mg_p_per_l is not None
        assert 1.0 <= p_al_mg_p2o5_per_100g <= 250.0
        assert 0.1 <= p_cacl2_mg_p_per_l <= 100.0
    if crop_group is CropPhosphorusCode.ARABLE:
        assert p_water_mg_p2o5_per_l is not None
        assert 1.0 <= p_water_mg_p2o5_per_l <= 250.0
    if crop_group is CropPhosphorusCode.GRASS:
        value = log(p_cacl2_mg_p_per_l) * (-0.0114 * p_al_mg_p2o5_per_100g + 2.5) + 0.0251 * p_al_mg_p2o5_per_100g + 2.0
        return PhosphateIndex(max(0.0, value))
    if crop_group is CropPhosphorusCode.MAIZE:
        return PhosphateIndex(p_cacl2_mg_p_per_l + 0.05 * (p_al_mg_p2o5_per_100g / p_cacl2_mg_p_per_l))
    if crop_group is CropPhosphorusCode.ARABLE:
        return PhosphateIndex(p_water_mg_p2o5_per_l * 0.1)
    return PhosphateIndex(0.0)


def ind_phosphate_availability(phosphate_index: PhosphateIndex) -> GenericScore:
    assert 0.0 <= phosphate_index <= 100.0
    return GenericScore(evaluate_logistic(phosphate_index, growth_rate=1.3, midpoint=1.3, shape=0.35))


__all__ = ["calc_phosphate_availability", "ind_phosphate_availability"]
