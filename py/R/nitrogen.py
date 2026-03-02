from __future__ import annotations

from math import exp

from .data import crop_record, soil_record
from .state_shared import evaluate_parabolic
from .types import (
    AgriculturalSoilTypeCode,
    BrpCropCode,
    BulkDensityKgPerM3,
    CarbonNitrogenRatio,
    CropNitrogenGroupCode,
    GenericScore,
    GrassAgeYears,
    NutrientSoilGroupCode,
    OrganicCarbonKgPerHa,
    OrganicNitrogenMgPerKg,
)


def calc_nlv(
    crop_code: BrpCropCode,
    soil_code: AgriculturalSoilTypeCode,
    organic_n_mg_per_kg: OrganicNitrogenMgPerKg,
    carbon_nitrogen_ratio: CarbonNitrogenRatio,
    organic_carbon_kg_per_ha: OrganicCarbonKgPerHa,
    bulk_density_kg_per_m3: BulkDensityKgPerM3,
    grass_age_years: GrassAgeYears,
) -> float:
    assert 0.1 <= organic_n_mg_per_kg <= 30000.0
    assert organic_carbon_kg_per_ha > 0.0
    assert 100.0 <= bulk_density_kg_per_m3 <= 1900.0
    assert 0.1 <= carbon_nitrogen_ratio <= 50.0
    assert 0.0 <= grass_age_years <= 99.0
    crop_n = crop_record(crop_code).crop_n
    soiltype_n = soil_record(soil_code).soiltype_n
    if crop_n is CropNitrogenGroupCode.GRASS:
        if soiltype_n is NutrientSoilGroupCode.SAND:
            if grass_age_years < 4:
                a = 30.79
            elif grass_age_years < 7:
                a = 28.36
            elif grass_age_years < 10:
                a = 27.78
            else:
                a = 26.57
            value = 78.0 + a * (organic_n_mg_per_kg / 1000.0) ** 1.0046
            return min(value, 200.0)
        if soiltype_n is NutrientSoilGroupCode.CLAY:
            if grass_age_years < 4:
                a = 34.25
            elif grass_age_years < 7:
                a = 31.54
            elif grass_age_years < 10:
                a = 30.90
            else:
                a = 29.56
            value = 31.7 + a * (organic_n_mg_per_kg / 1000.0) ** 1.0046
            return min(value, 250.0)
        if soiltype_n is NutrientSoilGroupCode.PEAT:
            return 250.0
    param_a = 20.0
    param_b = 2 ** ((14.1 - 9.0) / 9.0)
    param_cn_micro = 10.0
    param_t = 5.0 / 12.0
    param_diss_micro = 2.0
    c_diss = organic_carbon_kg_per_ha * (1.0 - exp(4.7 * ((param_a + param_b * param_t) ** -0.6 - param_a**-0.6)))
    c_ass = c_diss / param_diss_micro
    value = ((c_diss + c_ass) / carbon_nitrogen_ratio) - (c_ass / param_cn_micro)
    return max(-30.0, min(value, 250.0))


def ind_nitrogen(nitrogen_supply_index: float, crop_code: BrpCropCode) -> GenericScore:
    assert -30.0 <= nitrogen_supply_index <= 250.0
    crop_n = crop_record(crop_code).crop_n
    if crop_n is CropNitrogenGroupCode.GRASS:
        return GenericScore(evaluate_parabolic(nitrogen_supply_index, 140.0))
    return GenericScore(evaluate_parabolic(nitrogen_supply_index, 100.0))


__all__ = ["calc_nlv", "ind_nitrogen"]
