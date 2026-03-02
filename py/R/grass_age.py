from __future__ import annotations

from .data import crop_record
from .types import BrpCropCode


def calc_grass_age(field_ids: list[int | str], crop_codes: list[BrpCropCode]) -> list[int]:
    assert len(field_ids) == len(crop_codes) and len(field_ids) > 0
    categories = [crop_record(code).category for code in crop_codes]
    grass_flags = [1 if category == "grasland" else 0 for category in categories]
    values = [0] * len(field_ids)
    start = 0
    while start < len(field_ids):
        end = start + 1
        while end < len(field_ids) and field_ids[end] == field_ids[start] and grass_flags[end] == grass_flags[start]:
            end += 1
        if grass_flags[start] == 1:
            run_length = end - start
            for index in range(start, end):
                values[index] = run_length - (index - start)
        start = end
    return values


__all__ = ["calc_grass_age"]
