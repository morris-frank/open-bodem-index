from __future__ import annotations

from .data import crop_record
from .types import BrpCropCode, RotationCropGroup


def calc_rotation_fraction(
    field_ids: list[int | str], crop_codes: list[BrpCropCode], crop: RotationCropGroup
) -> list[float]:
    assert len(field_ids) == len(crop_codes) and len(field_ids) > 0
    assert isinstance(crop, RotationCropGroup)
    rotations = [crop_record(code).rotation for code in crop_codes]
    normalized: list[str] = []
    for rotation in rotations:
        if crop is RotationCropGroup.REST_CROP:
            normalized.append(
                "rustgewas"
                if rotation in {"catchcrop", "catchgrop", "clover", "grass", "alfalfa", "cereal", "rapeseed"}
                else rotation
            )
        elif crop is RotationCropGroup.DEEP_REST_CROP:
            normalized.append("rustgewasdiep" if rotation in {"clover", "alfalfa", "rapeseed"} else rotation)
        else:
            normalized.append(
                rotation
                if rotation
                not in {"alfalfa", "catchcrop", "cereal", "clover", "nature", "rapeseed", "rustgewas", "rustgewasdiep"}
                else "other"
            )
    selected = [1 if value == crop.value else 0 for value in normalized]
    fractions_by_field: dict[int | str, float] = {}
    for current_field in set(field_ids):
        members = [selected[index] for index, value in enumerate(field_ids) if value == current_field]
        fractions_by_field[current_field] = sum(members) / len(members)
    return [fractions_by_field[value] for value in field_ids]


__all__ = ["calc_rotation_fraction"]
