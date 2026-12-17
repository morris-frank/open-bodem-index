from __future__ import annotations

from math import sqrt

from .types import (
    AggregateStabilityDistance,
    CalciumOccupancyPct,
    CationExchangeCapacityMmolcPerKg,
    GenericScore,
    MagnesiumOccupancyPct,
    OrganicMatterPct,
    PotassiumOccupancyPct,
)


def calc_cec(
    cation_exchange_capacity_mmolc_per_kg: CationExchangeCapacityMmolcPerKg,
) -> CationExchangeCapacityMmolcPerKg:
    assert 0.0 <= cation_exchange_capacity_mmolc_per_kg <= 1000.0
    return cation_exchange_capacity_mmolc_per_kg


def calc_aggregate_stability(
    is_sandy_soil: bool,
    organic_matter_pct: OrganicMatterPct,
    potassium_occupancy_pct: PotassiumOccupancyPct,
    calcium_occupancy_pct: CalciumOccupancyPct,
    magnesium_occupancy_pct: MagnesiumOccupancyPct,
) -> AggregateStabilityDistance:
    assert 0.0 <= organic_matter_pct <= 100.0
    assert 0.0 <= potassium_occupancy_pct <= 50.0
    assert 0.0 <= calcium_occupancy_pct <= 400.0
    assert 0.0 <= magnesium_occupancy_pct <= 50.0
    calcium_target = 80.0 if is_sandy_soil else 85.0
    distance = (
        sqrt(
            (calcium_occupancy_pct - calcium_target) ** 2
            + (magnesium_occupancy_pct - 8.0) ** 2
            + (potassium_occupancy_pct - 3.5) ** 2
        )
        / 125.0
    )
    if organic_matter_pct > 25.0:
        return 0.0
    return min(1.0, distance)


def ind_cec(cec_index: CationExchangeCapacityMmolcPerKg) -> GenericScore:
    assert 0.0 <= cec_index <= 1000.0
    return min(cec_index * 0.01, 1.0)


def ind_aggregate_stability(aggregate_stability_distance: AggregateStabilityDistance) -> GenericScore:
    assert 0.0 <= aggregate_stability_distance <= 1.0
    return 1.0 - aggregate_stability_distance


calc_aggregatestability = calc_aggregate_stability
ind_aggregatestability = ind_aggregate_stability

__all__ = [
    "calc_cec",
    "calc_aggregate_stability",
    "calc_aggregatestability",
    "ind_cec",
    "ind_aggregate_stability",
    "ind_aggregatestability",
]
