from __future__ import annotations

from .state_shared import (
    evaluate_logistic,
    normalize_mineral_fractions,
    pf_curve,
    ptf_wosten_2001,
    raise_not_implemented,
)
from .types import ClayPct, GenericScore, HydraulicParameters, OrganicMatterPct, SandPct, SiltPct, WaterRetentionKind


def calc_waterretention(
    clay_pct: ClayPct,
    sand_pct: SandPct,
    silt_pct: SiltPct,
    organic_matter_pct: OrganicMatterPct,
    output: WaterRetentionKind = WaterRetentionKind.PLANT_AVAILABLE_WATER,
    ptf: str = "Wosten2001",
) -> float:
    assert 0.0 <= clay_pct <= 100.0
    assert 0.0 <= sand_pct <= 100.0
    assert 0.0 <= silt_pct <= 100.0
    assert 0.0 < organic_matter_pct <= 100.0
    assert isinstance(output, WaterRetentionKind)
    if ptf != "Wosten2001":
        raise_not_implemented("Skipped for now: other pedotransfer variants are lower priority.")
    norm_clay, _, norm_silt = normalize_mineral_fractions(clay_pct, sand_pct, silt_pct)
    loam_pct = norm_clay + norm_silt
    params = ptf_wosten_2001(norm_clay, loam_pct, organic_matter_pct, sand_median_um=150.0, is_topsoil=True)
    wilting_point = pf_curve(-(10**4.2), params.theta_r, params.theta_s, params.alpha_per_cm, params.n_shape)
    field_capacity = pf_curve(-(10**2.0), params.theta_r, params.theta_s, params.alpha_per_cm, params.n_shape)
    water_holding_capacity = pf_curve(-1.0, params.theta_r, params.theta_s, params.alpha_per_cm, params.n_shape)
    depth_m = 0.3
    if output is WaterRetentionKind.WILTING_POINT:
        return wilting_point * depth_m * 1000.0
    if output is WaterRetentionKind.FIELD_CAPACITY:
        return field_capacity * depth_m * 1000.0
    if output is WaterRetentionKind.WATER_HOLDING_CAPACITY:
        return water_holding_capacity
    if output is WaterRetentionKind.PLANT_AVAILABLE_WATER:
        return abs(field_capacity - wilting_point) * depth_m * 1000.0
    return round(params.ksat_cm_per_day, 2)


def ind_waterretention(
    value: float, output: WaterRetentionKind = WaterRetentionKind.PLANT_AVAILABLE_WATER
) -> GenericScore:
    assert 0.0 <= value <= 1000.0
    assert isinstance(output, WaterRetentionKind)
    if output is WaterRetentionKind.PLANT_AVAILABLE_WATER:
        return evaluate_logistic(value, growth_rate=0.072, midpoint=45.0, shape=1.2)
    if output is WaterRetentionKind.KSAT:
        return evaluate_logistic(value, growth_rate=0.2, midpoint=6.0, shape=0.3)
    if output is WaterRetentionKind.WATER_HOLDING_CAPACITY:
        return evaluate_logistic(value, growth_rate=10.0, midpoint=0.2, shape=0.3)
    return evaluate_logistic(value, growth_rate=0.05, midpoint=10.0, shape=0.1)


def ptf_wosten_1999(*_: object, **__: object) -> HydraulicParameters:
    raise_not_implemented("Skipped for now: older pedotransfer variant is lower priority.")


def ptf_class(*_: object, **__: object) -> HydraulicParameters:
    raise_not_implemented("Skipped for now: class lookup is lower priority.")


pF_curve = pf_curve
pFpara_ptf_Wosten2001 = ptf_wosten_2001
pFpara_ptf_Wosten1999 = ptf_wosten_1999
pFpara_class = ptf_class

__all__ = [
    "calc_waterretention",
    "ind_waterretention",
    "pf_curve",
    "pF_curve",
    "ptf_wosten_2001",
    "pFpara_ptf_Wosten2001",
    "ptf_wosten_1999",
    "pFpara_ptf_Wosten1999",
    "ptf_class",
    "pFpara_class",
]
