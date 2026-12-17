from __future__ import annotations

from .data import crop_record, load_tbl_ph_delta, soil_record
from .state_shared import evaluate_logistic
from .types import (
    AgriculturalSoilTypeCode,
    BrpCropCode,
    ClayPct,
    CropPlanFraction,
    GenericScore,
    OrganicMatterPct,
    PhCaCl2,
)


def _find_ph_optimum(
    table_name: str, clay_pct: float, organic_matter_pct: float, potato_fraction: float, sugarbeet_fraction: float
) -> float:
    for row in load_tbl_ph_delta():
        if row.table != table_name:
            continue
        if row.lutum_low is not None and not (row.lutum_low <= clay_pct < row.lutum_high):
            continue
        if not (row.om_low <= organic_matter_pct < row.om_high):
            continue
        if row.potato_low is not None and not (row.potato_low <= potato_fraction < row.potato_high):
            continue
        if row.sugarbeet_low is not None and not (row.sugarbeet_low <= sugarbeet_fraction < row.sugarbeet_high):
            continue
        return row.ph_optimum
    raise AssertionError("No matching pH optimum row found.")


def calc_ph_delta(
    crop_code: BrpCropCode,
    soil_code: AgriculturalSoilTypeCode,
    organic_matter_pct: OrganicMatterPct,
    clay_pct: ClayPct,
    ph_cacl2: PhCaCl2,
    starch_fraction: CropPlanFraction,
    potato_fraction: CropPlanFraction,
    sugarbeet_fraction: CropPlanFraction,
    grass_fraction: CropPlanFraction,
    maize_fraction: CropPlanFraction,
    other_fraction: CropPlanFraction,
) -> float:
    assert 2.0 <= ph_cacl2 <= 10.0
    assert 0.0 <= organic_matter_pct <= 100.0
    assert 0.0 <= clay_pct <= 100.0
    for value in (starch_fraction, potato_fraction, sugarbeet_fraction, grass_fraction, maize_fraction, other_fraction):
        assert 0.0 <= value <= 1.0
    soil = soil_record(soil_code)
    crop = crop_record(crop_code)
    table_name = "5.1" if soil.soiltype_ph == 1 else "5.3"
    if starch_fraction > 0.1:
        table_name = "5.2"
    if grass_fraction + maize_fraction >= 0.5:
        table_name = "mh"
    if grass_fraction + maize_fraction >= 0.5 and "klaver" in crop.name.lower():
        table_name = "mh_kl"
    ph_optimum = _find_ph_optimum(
        table_name=table_name,
        clay_pct=clay_pct,
        organic_matter_pct=organic_matter_pct,
        potato_fraction=starch_fraction + potato_fraction,
        sugarbeet_fraction=sugarbeet_fraction,
    )
    return max(ph_optimum - ph_cacl2, 0.0)


def ind_ph(ph_delta: float) -> GenericScore:
    assert 0.0 <= ph_delta <= 5.0
    return GenericScore(1.0 - evaluate_logistic(ph_delta, 9.0, 0.3, 0.4, increasing=True))


__all__ = ["calc_ph_delta", "ind_ph"]
