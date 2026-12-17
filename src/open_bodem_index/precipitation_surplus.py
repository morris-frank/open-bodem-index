from __future__ import annotations

from .data import crop_record, load_crops_makkink, load_weather_obic
from .state_shared import evaluate_logistic
from .types import BrpCropCode, GenericScore, GrowthRate, Midpoint, MonthNumber, PrecipitationSurplusMm, ShapeParameter


def calc_psp(
    crop_code: BrpCropCode,
    green_manure: bool,
    green_start_month: MonthNumber = MonthNumber(10),
    green_terminate_month: MonthNumber = MonthNumber(3),
) -> PrecipitationSurplusMm:
    assert 8 <= green_start_month <= 12
    assert green_terminate_month in {10, 11, 12, 1, 2, 3, 4}
    crop = crop_record(crop_code)
    weather = load_weather_obic()
    makkink = load_crops_makkink()[crop.makkink]
    total = 0.0
    for month in range(1, 13):
        mcf = makkink[month]
        if (
            green_manure
            and mcf < 0.6
            and green_start_month > green_terminate_month
            and (month >= green_start_month or month <= green_terminate_month)
        ):
            mcf = 0.6
        if (
            green_manure
            and mcf < 0.6
            and green_start_month <= green_terminate_month
            and green_start_month <= month < green_terminate_month
        ):
            mcf = 0.6
        total += weather[month].precipitation_mean - weather[month].et_mean * mcf
    return PrecipitationSurplusMm(total)


def ind_psp(precipitation_surplus_mm: PrecipitationSurplusMm, crop_code: BrpCropCode) -> GenericScore:
    crop_record(crop_code)
    return GenericScore(
        evaluate_logistic(precipitation_surplus_mm, GrowthRate(0.02), Midpoint(300.0), ShapeParameter(2.5))
    )


__all__ = ["calc_psp", "ind_psp"]
