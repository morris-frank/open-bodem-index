from __future__ import annotations

from math import log

from .data import crop_record
from .types import (
    BrpCropCode,
    CompostFrequencyYears,
    CropNitrogenGroupCode,
    OrganicMatterPct,
    PAlMgP2O5Per100G,
    PWaterMgP2O5PerL,
)


def calc_sombalance(
    crop_code: BrpCropCode,
    organic_matter_pct: OrganicMatterPct,
    p_al_mg_p2o5_per_100g: PAlMgP2O5Per100G,
    p_water_mg_p2o5_per_l: PWaterMgP2O5PerL,
    compost_frequency_years: CompostFrequencyYears,
    green_manure: bool,
) -> float:
    assert 0.1 <= organic_matter_pct <= 100.0
    assert 1.0 <= p_al_mg_p2o5_per_100g <= 250.0
    assert 1.0 <= p_water_mg_p2o5_per_l <= 250.0
    assert 0.0 <= compost_frequency_years <= 100.0
    crop = crop_record(crop_code)
    crop_name = crop.name.lower()
    if organic_matter_pct > 23.0:
        c_diss = 3145.513
    else:
        c_diss = (
            organic_matter_pct
            * 0.1
            * 0.3
            * (-0.37 * log(organic_matter_pct) + 1.8398)
            * (10**6)
            * 0.0487
            * organic_matter_pct**-0.453
            * 0.57
        )
    crop_input = max(0.0, crop.eos) + max(0.0, crop.eos_residue)
    if crop.crop_n is CropNitrogenGroupCode.GRASS:
        slurry_ratio = 50.0 / 1.5
        if p_al_mg_p2o5_per_100g <= 16.0:
            manure_dose = 120.0 * slurry_ratio
        elif p_al_mg_p2o5_per_100g <= 27.0:
            manure_dose = 100.0 * slurry_ratio
        elif p_al_mg_p2o5_per_100g <= 50.0:
            manure_dose = 90.0 * slurry_ratio
        else:
            manure_dose = 80.0 * slurry_ratio
    else:
        slurry_ratio = 0.3 * 26.0 / 3.9 + 0.7 * 50.0 / 1.5
        if p_water_mg_p2o5_per_l <= 25.0:
            manure_dose = 0.85 * 120.0 * slurry_ratio
        elif p_water_mg_p2o5_per_l <= 36.0:
            manure_dose = 0.85 * 75.0 * slurry_ratio
        elif p_water_mg_p2o5_per_l <= 55.0:
            manure_dose = 0.85 * 60.0 * slurry_ratio
        else:
            manure_dose = 0.85 * 50.0 * slurry_ratio
    compost = (
        0.0
        if crop.crop_n is not CropNitrogenGroupCode.ARABLE or compost_frequency_years == 0
        else 15.0 * 218.0 / compost_frequency_years
    )
    catchcrop = 850.0 if green_manure else 0.0
    if "mais" in crop_name or "aardappel" in crop_name:
        catchcrop = 850.0
    return crop_input + manure_dose + compost + catchcrop - c_diss


__all__ = ["calc_sombalance"]
