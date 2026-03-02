from __future__ import annotations

from .data import crop_record
from .types import BrpCropCode, CropCategoryCode, RootDepthM


def calc_root_depth(crop_code: BrpCropCode) -> RootDepthM:
    category = crop_record(crop_code).category
    if category in {CropCategoryCode.ARABLE, CropCategoryCode.MAIZE, CropCategoryCode.NATURE}:
        return RootDepthM(0.25)
    if category is CropCategoryCode.GRASSLAND:
        return RootDepthM(0.1)
    raise AssertionError("Unsupported crop category for root depth.")


__all__ = ["calc_root_depth"]
