from __future__ import annotations

from .shared import BulkDensityKgPerM3, ClayPct, OrganicMatterPct


def calc_bulk_density(
    organic_matter_pct: OrganicMatterPct,
    clay_pct: ClayPct | None = None,
    is_clay_like_soil: bool | None = None,
) -> BulkDensityKgPerM3:
    assert 0.0 <= organic_matter_pct <= 100.0
    if clay_pct is None:
        assert is_clay_like_soil is not None, "Provide clay_pct or is_clay_like_soil."
    else:
        assert 0.0 <= clay_pct <= 100.0
    density_sand = 1000.0 / (0.02525 * organic_matter_pct + 0.6541)
    density_clay = (
        0.00000067 * organic_matter_pct**4
        - 0.00007792 * organic_matter_pct**3
        + 0.00314712 * organic_matter_pct**2
        - 0.06039523 * organic_matter_pct
        + 1.33932206
    ) * 1000.0
    if clay_pct is not None:
        clay_factor = min(1.0, clay_pct / 25.0)
        return clay_factor * density_clay + (1.0 - clay_factor) * density_sand
    return density_clay if is_clay_like_soil else density_sand


__all__ = ["calc_bulk_density"]
