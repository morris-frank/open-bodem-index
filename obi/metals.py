from __future__ import annotations

from math import exp, log, log10

from .data import crop_record, soil_record
from .state_shared import evaluate_logistic, evaluate_parabolic
from .types import (
    AgriculturalSoilTypeCode,
    BrpCropCode,
    ClayPct,
    CopperCaCl2UgPerKg,
    CropCategoryCode,
    GenericScore,
    ManganeseCaCl2UgPerKg,
    OrganicMatterPct,
    PhCaCl2,
    PotassiumCaCl2MgPerKg,
    ZincCaCl2UgPerKg,
)


def calc_copper_availability(
    crop_code: BrpCropCode,
    organic_matter_pct: OrganicMatterPct,
    clay_pct: ClayPct,
    potassium_cacl2_mg_per_kg: PotassiumCaCl2MgPerKg,
    manganese_cacl2_ug_per_kg: ManganeseCaCl2UgPerKg,
    copper_cacl2_ug_per_kg: CopperCaCl2UgPerKg,
) -> float:
    assert 0.1 <= copper_cacl2_ug_per_kg <= 1000.0
    assert 0.0 <= organic_matter_pct <= 100.0
    assert 0.1 <= manganese_cacl2_ug_per_kg <= 60000.0
    assert 0.0 <= clay_pct <= 100.0
    assert 1.0 <= potassium_cacl2_mg_per_kg <= 600.0
    crop_category = crop_record(crop_code).category
    if crop_category is CropCategoryCode.NATURE:
        return 0.0
    return exp(
        1.85
        + 0.1255 * log(copper_cacl2_ug_per_kg)
        + 0.01796 * organic_matter_pct
        + 0.0481 * log(manganese_cacl2_ug_per_kg)
        - 0.06222 * clay_pct
        + 0.01372 * clay_pct * log(copper_cacl2_ug_per_kg)
        - 0.1479 * log(potassium_cacl2_mg_per_kg)
    )


def calc_zinc_availability(
    crop_code: BrpCropCode,
    soil_code: AgriculturalSoilTypeCode,
    ph_cacl2: PhCaCl2,
    zinc_cacl2_ug_per_kg: ZincCaCl2UgPerKg,
) -> float:
    assert 5.0 <= zinc_cacl2_ug_per_kg <= 50000.0
    assert 3.0 <= ph_cacl2 <= 10.0
    crop_category = crop_record(crop_code).category
    soil_record(soil_code)
    if crop_category is CropCategoryCode.NATURE:
        return 0.0
    if crop_category is CropCategoryCode.GRASSLAND:
        value = 10 ** (-1.04 + 0.67 * log10(zinc_cacl2_ug_per_kg * 0.001) + 0.5 * ph_cacl2)
    else:
        value = 10 ** (0.88 + 0.56 * log10(zinc_cacl2_ug_per_kg * 0.001) + 0.13 * ph_cacl2)
    return min(value, 250.0)


def ind_copper(copper_index: float, crop_code: BrpCropCode) -> GenericScore:
    assert 0.0 <= copper_index <= 750.0
    if crop_record(crop_code).category is CropCategoryCode.GRASSLAND:
        return GenericScore(evaluate_logistic(copper_index, 1.1, 2.0, 0.4))
    return GenericScore(evaluate_logistic(copper_index, 1.4, 1.5, 0.1))


def ind_zinc(zinc_index: float) -> GenericScore:
    assert 0.0 <= zinc_index <= 250.0
    return GenericScore(max(0.4, evaluate_parabolic(zinc_index, 100.0)))


__all__ = ["calc_copper_availability", "calc_zinc_availability", "ind_copper", "ind_zinc"]
