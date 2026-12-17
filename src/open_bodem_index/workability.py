from __future__ import annotations

from math import asin

from .data import crop_record, load_season_obic, soil_record
from .state_shared import evaluate_logistic, interp_clamped
from .types import (
    AgriculturalSoilTypeCode,
    BrpCropCode,
    ClayPct,
    CropWaterStressCode,
    GenericScore,
    GroundwaterDepthCm,
    RelativeSeasonLength,
    SeasonYieldLossCode,
    SiltPct,
    WorkabilitySoilGroupCode,
    WorkingDepthCm,
)


def calc_workability(
    clay_pct: ClayPct,
    silt_pct: SiltPct,
    crop_code: BrpCropCode,
    soil_code: AgriculturalSoilTypeCode,
    glg_cm: GroundwaterDepthCm,
    ghg_cm: GroundwaterDepthCm,
    zcrit_cm: WorkingDepthCm,
    calcyieldloss: bool = False,
) -> float:
    assert 0.0 <= clay_pct <= 100.0
    assert 0.0 <= silt_pct <= 100.0
    assert glg_cm >= 0.0
    assert ghg_cm >= 0.0
    assert ghg_cm < glg_cm
    assert 0.0 <= zcrit_cm <= 400.0
    crop = crop_record(crop_code)
    soil = soil_record(soil_code)
    season = load_season_obic()[(crop.season, soil.soiltype_m)]
    if soil.soiltype_m is WorkabilitySoilGroupCode.SAND and silt_pct < 10.0:
        gws_sub_workingdepth, spring_depth = 45.0, 35.0
    elif soil.soiltype_m is WorkabilitySoilGroupCode.SAND and silt_pct < 20.0:
        gws_sub_workingdepth, spring_depth = 55.0, 30.0
    elif soil.soiltype_m is WorkabilitySoilGroupCode.SAND:
        gws_sub_workingdepth, spring_depth = 60.0, 30.0
    elif soil.soiltype_m is WorkabilitySoilGroupCode.LOESS:
        gws_sub_workingdepth, spring_depth = 65.0, 12.0
    elif soil.soiltype_m is WorkabilitySoilGroupCode.PEAT:
        gws_sub_workingdepth, spring_depth = 55.0, 22.0
    elif clay_pct < 17.0:
        gws_sub_workingdepth, spring_depth = 85.0, 12.0
    elif clay_pct < 25.0:
        gws_sub_workingdepth, spring_depth = 75.0, 15.0
    elif clay_pct < 35.0:
        gws_sub_workingdepth, spring_depth = 65.0, 15.0
    else:
        gws_sub_workingdepth, spring_depth = 45.0, 15.0
    if crop.waterstress in {
        CropWaterStressCode.TREE_NURSERY,
        CropWaterStressCode.OTHER_TREE_NURSERY,
        CropWaterStressCode.LARGE_FRUIT,
        CropWaterStressCode.GRASSLAND_WITHOUT_RESEEDING,
        CropWaterStressCode.GRASSLAND_WITH_RESEEDING,
    }:
        spring_depth = 0.0
    rdh_spring = gws_sub_workingdepth + spring_depth
    rdh_fall = gws_sub_workingdepth
    rd_spring = min(rdh_spring, zcrit_cm)
    rd_fall = min(rdh_fall, zcrit_cm)

    def required_depth_day(required_depth: float) -> int:
        if required_depth < ghg_cm:
            return 1
        if required_depth >= glg_cm:
            return 228
        return round(
            138.0 - (asin((-required_depth - 0.5 * (-ghg_cm - glg_cm)) / (0.5 * (-ghg_cm + glg_cm))) / 0.0172024)
        )

    req_spring_day = required_depth_day(rd_spring)
    req_fall_day = required_depth_day(rd_fall)
    early_deficit = max(0.0, season.req_days_pre_glg - (228.0 - req_spring_day))
    late_deficit = max(0.0, season.req_days_post_glg - (228.0 - req_fall_day))
    rsl = (season.total_days - late_deficit - early_deficit) / season.total_days
    if not calcyieldloss:
        return max(0.0, rsl)
    if season.derving is SeasonYieldLossCode.SOWN_VEGETABLES:
        yl = 538.0 * rsl**2 - 1144.0 * rsl + 606.0
    elif season.derving is SeasonYieldLossCode.SUMMER_CEREALS:
        yl = 232.0 * rsl**2 - 475.0 * rsl + 243.0
    elif season.derving is SeasonYieldLossCode.PLANTED_VEGETABLES:
        yl = 392.0 * rsl**2 - 785.0 * rsl + 393.0
    elif season.derving is SeasonYieldLossCode.WINTER_CEREALS:
        yl = (232.0 * rsl**2 - 475.0 * rsl + 243.0) * 0.85 / 2.0
    elif season.derving is SeasonYieldLossCode.TREE_NURSERY:
        yl = (538.0 * rsl**2 - 1144.0 * rsl + 606.0) / 2.0
    elif season.derving is SeasonYieldLossCode.GRASSLAND:
        x = (0.0, 0.08, 0.22, 0.43, 0.55, 0.6, 0.8, 0.9, 1.0)
        y = (
            100.0,
            72.0 if soil.soiltype_m is not WorkabilitySoilGroupCode.PEAT else 59.0,
            68.0 if soil.soiltype_m is not WorkabilitySoilGroupCode.PEAT else 54.0,
            51.0 if soil.soiltype_m is not WorkabilitySoilGroupCode.PEAT else 41.0,
            43.0 if soil.soiltype_m is not WorkabilitySoilGroupCode.PEAT else 38.0,
            41.0 if soil.soiltype_m is not WorkabilitySoilGroupCode.PEAT else 36.0,
            29.0 if soil.soiltype_m is not WorkabilitySoilGroupCode.PEAT else 28.0,
            25.0,
            23.0,
        )
        yl = interp_clamped(rsl, x, y)
    else:
        yl = 100.0 * rsl**2 - 200.0 * rsl + 100.0
    yield_fraction = max(0.0, 1.0 - 0.01 * yl)
    if season.derving is SeasonYieldLossCode.GRASSLAND:
        return evaluate_logistic(yield_fraction, 16.0, 0.5, 0.5)
    return yield_fraction


def ind_workability(relative_season_length: RelativeSeasonLength, crop_code: BrpCropCode) -> GenericScore:
    assert 0.0 <= relative_season_length <= 1.0
    crop_season = crop_record(crop_code).season
    if relative_season_length == 1.0:
        return GenericScore(1.0)
    if crop_season.startswith("beweid"):
        return GenericScore(evaluate_logistic(relative_season_length, 9.0, 0.5, 1.0))
    return GenericScore(evaluate_logistic(relative_season_length, 15.0, 0.75, 1.0))


__all__ = ["calc_workability", "ind_workability"]
