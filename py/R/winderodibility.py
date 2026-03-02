from __future__ import annotations

from math import log

from .data import crop_record
from .types import BrpCropCode, ClayPct, CropNitrogenGroupCode, GenericScore, SiltPct


def calc_winderodibility(crop_code: BrpCropCode, clay_pct: ClayPct, silt_pct: SiltPct) -> float:
    assert 0.0 <= clay_pct <= 100.0
    assert 0.0 <= silt_pct <= 100.0
    crop_n = crop_record(crop_code).crop_n
    loam = max(3.0, clay_pct + silt_pct)
    value = -0.286 * log(loam) + 1.3264
    if crop_n is not CropNitrogenGroupCode.AKKERBOUW:
        return 0.0
    return max(0.0, min(1.0, value))


def ind_winderodibility(wind_erodibility_factor: float) -> GenericScore:
    assert 0.0 <= wind_erodibility_factor <= 1.0
    return GenericScore(1.0 - wind_erodibility_factor)


__all__ = ["calc_winderodibility", "ind_winderodibility"]
