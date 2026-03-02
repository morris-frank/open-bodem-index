from __future__ import annotations

from .shared import BulkDensityKgPerM3, OrganicMatterPct, RootDepthM


def calc_organic_carbon(
    organic_matter_pct: OrganicMatterPct,
    bulk_density_kg_per_m3: BulkDensityKgPerM3,
    root_depth_m: RootDepthM,
) -> float:
    assert 0.0 <= organic_matter_pct <= 100.0
    assert 100.0 <= bulk_density_kg_per_m3 <= 1900.0
    assert 0.0 <= root_depth_m <= 2.0
    area_per_hectare_m2 = 10_000.0
    organic_matter_fraction = organic_matter_pct / 100.0
    return 0.58 * organic_matter_fraction * area_per_hectare_m2 * root_depth_m * bulk_density_kg_per_m3


__all__ = ["calc_organic_carbon"]
