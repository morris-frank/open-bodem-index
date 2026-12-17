from __future__ import annotations

from math import exp, log

from .data import crop_record, soil_record
from .state_shared import evaluate_logistic, matches_pattern
from .types import (
    AgriculturalSoilTypeCode,
    BrpCropCode,
    CationExchangeCapacityMmolcPerKg,
    ClayPct,
    CropCategoryCode,
    GenericScore,
    OrganicMatterPct,
    PhCaCl2,
    PotassiumCaCl2MgPerKg,
    PotassiumOccupancyPct,
)


def calc_potassium_availability(
    crop_code: BrpCropCode,
    soil_code: AgriculturalSoilTypeCode,
    organic_matter_pct: OrganicMatterPct,
    clay_pct: ClayPct,
    ph_cacl2: PhCaCl2,
    cec_mmolc_per_kg: CationExchangeCapacityMmolcPerKg,
    potassium_occupancy_pct: PotassiumOccupancyPct,
    potassium_cacl2_mg_per_kg: PotassiumCaCl2MgPerKg,
) -> float:
    assert 3.0 <= ph_cacl2 <= 10.0
    assert 0.0 <= potassium_cacl2_mg_per_kg <= 800.0
    assert 0.1 <= potassium_occupancy_pct <= 50.0
    assert 1.0 <= cec_mmolc_per_kg <= 1000.0
    assert 0.0 <= organic_matter_pct <= 100.0
    assert 0.0 <= clay_pct <= 100.0
    crop = crop_record(crop_code)
    soil = soil_record(soil_code)
    soil_name = soil.code.value
    if crop.category is CropCategoryCode.GRASSLAND:
        capped_cec = min(cec_mmolc_per_kg, 400.0)
        return 4.0 - exp(
            -0.08551 * potassium_cacl2_mg_per_kg
            + 0.5264 * log(potassium_cacl2_mg_per_kg)
            - 0.001607 * capped_cec
            + 0.1275 * log(capped_cec)
            + 0.010836 * potassium_cacl2_mg_per_kg * log(capped_cec)
        )
    if crop.category is CropCategoryCode.MAIZE:
        return (1.0 - (120.0 - potassium_cacl2_mg_per_kg) / 120.0) * 2.5
    if crop.category is CropCategoryCode.NATURE:
        return 0.0
    if matches_pattern(soil_name, r"duin|rivier|maas|klei"):
        b = 1.513 if clay_pct <= 11.0 else 0.60226 + 1.27576 / (1.0 + 0.09891 * clay_pct)
    elif "zeeklei" in soil_name:
        b = 1.513 if clay_pct <= 5.0 else 0.60226 + 1.27576 / (1.0 + 0.09891 * clay_pct)
    elif "loess" in soil_name:
        b = (
            1.513
            if clay_pct <= 11.0
            else 1.75 - 0.04 * 2.0 * clay_pct + 0.00068 * (2.0 * clay_pct) ** 2 - 0.0000041 * (2.0 * clay_pct) ** 3
        )
    else:
        b = 1.513
    ph_kcl = min(7.0, (ph_cacl2 - 0.5262) / 0.9288)
    if matches_pattern(soil_name, r"zand|dal|veen"):
        correction_factor = 20.0 / (10.0 + organic_matter_pct)
    elif matches_pattern(soil_name, r"zeeklei"):
        correction_factor = b
    else:
        correction_factor = b / (0.15 * ph_kcl - 0.05)
    potassium_cohex_mg_per_kg = potassium_occupancy_pct * cec_mmolc_per_kg * 0.01 * 39.098
    if matches_pattern(soil_name, r"zand|dal|veen"):
        kindex1 = potassium_cacl2_mg_per_kg * correction_factor * 0.12046
        kindex2 = (potassium_cohex_mg_per_kg - 0.17 * cec_mmolc_per_kg) * correction_factor * 0.12046
    elif matches_pattern(soil_name, r"klei"):
        kindex1 = (1.56 * potassium_cacl2_mg_per_kg - 17.0 + 0.29 * cec_mmolc_per_kg) * correction_factor * 0.12046
        kindex2 = potassium_cohex_mg_per_kg * correction_factor * 0.12046
    else:
        kindex1 = potassium_cohex_mg_per_kg * 1.2047 * 0.1
        kindex2 = potassium_cohex_mg_per_kg * 1.2047 * 0.1
    if kindex2 < 0.0:
        kindex2 = kindex1
    if kindex1 < 0.0:
        kindex1 = kindex2
    return max(0.0, 0.5 * (kindex1 + kindex2))


def ind_potassium(
    potassium_index: float,
    crop_code: BrpCropCode,
    soil_code: AgriculturalSoilTypeCode,
    organic_matter_pct: OrganicMatterPct,
) -> GenericScore:
    assert 0.0 <= potassium_index <= 2000.0
    assert 0.0 <= organic_matter_pct <= 100.0
    crop = crop_record(crop_code)
    soil_name = AgriculturalSoilTypeCode(soil_code).value
    if crop.category in {CropCategoryCode.GRASSLAND, CropCategoryCode.MAIZE}:
        return GenericScore(evaluate_logistic(potassium_index, 8.0, 2.5, 8.0))
    if crop.category is CropCategoryCode.NATURE:
        return GenericScore(1.0)
    if matches_pattern(soil_name, r"zand|dal|veen"):
        return GenericScore(evaluate_logistic(potassium_index, 0.3, 9.0, 1.1))
    if matches_pattern(soil_name, r"klei") and organic_matter_pct <= 10.0:
        return GenericScore(evaluate_logistic(potassium_index, 0.5, 11.5, 1.1))
    if matches_pattern(soil_name, r"klei") and organic_matter_pct > 10.0:
        return GenericScore(evaluate_logistic(potassium_index, 0.4, 11.5, 1.1))
    return GenericScore(evaluate_logistic(potassium_index, 0.5, 11.5, 1.1))


__all__ = ["calc_potassium_availability", "ind_potassium"]
