from __future__ import annotations

from .data import crop_record
from .state_shared import evaluate_logistic, matches_pattern
from .types import (
    AgriculturalSoilTypeCode,
    BrpCropCode,
    CationExchangeCapacityMmolcPerKg,
    ClayPct,
    CropCategoryCode,
    GenericScore,
    MagnesiumCaCl2MgPerKg,
    OrganicMatterPct,
    PhCaCl2,
    PotassiumCaCl2MgPerKg,
    PotassiumOccupancyPct,
)


def calc_magnesium_availability(
    crop_code: BrpCropCode,
    soil_code: AgriculturalSoilTypeCode,
    organic_matter_pct: OrganicMatterPct,
    clay_pct: ClayPct,
    ph_cacl2: PhCaCl2,
    cec_mmolc_per_kg: CationExchangeCapacityMmolcPerKg,
    potassium_occupancy_pct: PotassiumOccupancyPct,
    magnesium_cacl2_mg_per_kg: MagnesiumCaCl2MgPerKg,
    potassium_cacl2_mg_per_kg: PotassiumCaCl2MgPerKg,
) -> float:
    assert 1.0 <= magnesium_cacl2_mg_per_kg <= 1100.0
    assert 3.0 <= ph_cacl2 <= 10.0
    assert 1.0 <= cec_mmolc_per_kg <= 1000.0
    assert 1.0 <= potassium_cacl2_mg_per_kg <= 600.0
    assert 0.1 <= potassium_occupancy_pct <= 50.0
    assert 0.0 <= organic_matter_pct <= 100.0
    assert 0.0 <= clay_pct <= 100.0
    crop = crop_record(crop_code)
    soil_name = AgriculturalSoilTypeCode(soil_code).value
    if crop.category in {CropCategoryCode.ARABLE, CropCategoryCode.MAIZE}:
        return magnesium_cacl2_mg_per_kg
    if crop.category is CropCategoryCode.NATURE:
        return 0.0
    if matches_pattern(soil_name, r"zand|loess|dalgrond"):
        return magnesium_cacl2_mg_per_kg
    magnesium_nacl = magnesium_cacl2_mg_per_kg * 1.987 - 6.8
    ph_kcl = (ph_cacl2 - 0.5262) / 0.9288
    if matches_pattern(soil_name, r"zeeklei|veen|moerige_klei"):
        slib_pct = clay_pct / 0.67
    elif matches_pattern(soil_name, r"rivierklei"):
        slib_pct = clay_pct / 0.61
    else:
        slib_pct = clay_pct / 0.55
    correction_factor = 2.08 if organic_matter_pct <= 3.0 else 5.703 * organic_matter_pct**-0.7996
    potassium_cohex_mg_per_kg = cec_mmolc_per_kg * potassium_occupancy_pct * 0.01 * 39.098
    kg1 = (1.56 * potassium_cacl2_mg_per_kg - 17.0 + 0.29 * cec_mmolc_per_kg) * correction_factor * 0.12046
    kg2 = potassium_cohex_mg_per_kg * correction_factor * 0.12046
    kg = 0.5 * (kg1 + kg2)
    if "veen" in soil_name:
        mg_pred = max(3.3284 + 0.001058 * magnesium_nacl - 0.02059 * kg - 0.01163 * clay_pct - 0.2691 * ph_kcl, 0.0)
    else:
        mg_pred = max(
            2.6688 + 0.001563 * magnesium_nacl - 0.01738 * kg - 0.04175 * organic_matter_pct - 0.015128 * slib_pct, 0.0
        )
    return min(100.0 * (mg_pred / 2.0), 100.0)


def ind_magnesium(magnesium_index: float, crop_code: BrpCropCode, soil_code: AgriculturalSoilTypeCode) -> GenericScore:
    assert -1.0 <= magnesium_index <= 1200.0
    crop = crop_record(crop_code)
    soil_name = AgriculturalSoilTypeCode(soil_code).value
    if crop.category in {CropCategoryCode.ARABLE, CropCategoryCode.MAIZE}:
        return GenericScore(evaluate_logistic(magnesium_index, 0.206, 45.0, 2.39))
    if crop.category is CropCategoryCode.NATURE:
        return GenericScore(1.0)
    if matches_pattern(soil_name, r"zand|loess|dalgrond"):
        return GenericScore(evaluate_logistic(magnesium_index, 0.075, 80.0, 2.0))
    return GenericScore(evaluate_logistic(magnesium_index, 0.15, 75.0, 1.0))


__all__ = ["calc_magnesium_availability", "ind_magnesium"]
