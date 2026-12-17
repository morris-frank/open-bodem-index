from __future__ import annotations

from .data import crop_record, load_crops_makkink
from .types import BrpCropCode, MakkinkRecord, MonthNumber


def calc_makkink(crop_code: BrpCropCode) -> list[MakkinkRecord]:
    crop = crop_record(crop_code)
    profile = load_crops_makkink()[crop.makkink]
    rows: list[MakkinkRecord] = []
    for month in range(1, 13):
        mcf = profile[month]
        rows.append(
            MakkinkRecord(
                crop_makkink=crop.makkink, month=MonthNumber(month), year=1, mcf=mcf, crop_cover=1 if mcf > 0.36 else 0
            )
        )
    return rows


__all__ = ["calc_makkink"]
