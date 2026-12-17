from __future__ import annotations

from .data import crop_record, soil_record
from .state_shared import evaluate_logistic
from .types import (
    AgriculturalSoilTypeCode,
    BrpCropCode,
    CropCategoryCode,
    GenericScore,
    NutrientSoilGroupCode,
    PotentiallyMineralizableNitrogenMgPerKg,
)


def calc_pmn(
    crop_code: BrpCropCode,
    soil_code: AgriculturalSoilTypeCode,
    potentially_mineralizable_n_mg_per_kg: PotentiallyMineralizableNitrogenMgPerKg,
) -> float:
    assert 0.0 <= potentially_mineralizable_n_mg_per_kg <= 1000.0
    crop_category = crop_record(crop_code).category
    soiltype_n = soil_record(soil_code).soiltype_n
    cf = 1.0
    if (
        crop_category in {CropCategoryCode.MAIZE, CropCategoryCode.GRASSLAND}
        and soiltype_n is NutrientSoilGroupCode.CLAY
    ):
        cf = 137.0 / 120.0
    elif (
        crop_category in {CropCategoryCode.MAIZE, CropCategoryCode.GRASSLAND}
        and soiltype_n is NutrientSoilGroupCode.PEAT
    ):
        cf = 1.0
    elif (
        crop_category in {CropCategoryCode.MAIZE, CropCategoryCode.GRASSLAND}
        and soiltype_n is NutrientSoilGroupCode.SAND
    ):
        cf = 84.0 / 89.0
    elif crop_category is CropCategoryCode.ARABLE and soiltype_n is NutrientSoilGroupCode.SAND:
        cf = 37.0 / 45.0
    elif crop_category is CropCategoryCode.ARABLE and soiltype_n is NutrientSoilGroupCode.CLAY:
        cf = 22.0 / 42.0
    return min(potentially_mineralizable_n_mg_per_kg * cf, 500.0)


def ind_pmn(pmn_index: float) -> GenericScore:
    assert 0.0 <= pmn_index <= 501.0
    return GenericScore(evaluate_logistic(pmn_index, 0.2, 20.0, 1.2))


__all__ = ["calc_pmn", "ind_pmn"]
