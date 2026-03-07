from __future__ import annotations

from .state_shared import evaluate_logistic, normalize_mineral_fractions, ptf_wosten_2001, raise_not_implemented
from .types import ClayPct, GenericScore, OrganicMatterPct, PermeabilityCmPerDay, SandPct, SiltPct


def calc_permeability(
    clay_pct: ClayPct,
    sand_pct: SandPct,
    silt_pct: SiltPct,
    organic_matter_pct: OrganicMatterPct,
) -> PermeabilityCmPerDay:
    assert 0.0 <= clay_pct <= 100.0
    assert 0.0 <= sand_pct <= 100.0
    assert 0.0 <= silt_pct <= 100.0
    assert 0.0 < organic_matter_pct <= 100.0
    normalized_clay, _, normalized_silt = normalize_mineral_fractions(clay_pct, sand_pct, silt_pct)
    loam_pct = normalized_clay + normalized_silt
    params = ptf_wosten_2001(
        clay_pct=normalized_clay,
        loam_pct=loam_pct,
        organic_matter_pct=organic_matter_pct,
        sand_median_um=150.0,
        is_topsoil=True,
    )
    numerator = params.ksat_cm_per_day * (
        (
            (1.0 + params.alpha_per_cm * params.theta_r**params.n_shape) ** (1.0 - 1.0 / params.n_shape)
            - params.alpha_per_cm * params.theta_r ** (params.n_shape - 1.0)
        )
        ** 2
    )
    denominator = (1.0 + params.alpha_per_cm * params.theta_r**params.n_shape) ** (
        (1.0 - 1.0 / params.n_shape) * (params.l_shape + 2.0)
    )
    return numerator / denominator


def ind_permeability(permeability_cm_per_day: PermeabilityCmPerDay) -> GenericScore:
    assert permeability_cm_per_day >= 0.0
    return evaluate_logistic(permeability_cm_per_day, growth_rate=0.08, midpoint=50.0, shape=0.4)


def ind_gw_recharge(*_: object, **__: object) -> GenericScore:
    raise_not_implemented("Skipped for now: depends on Dutch groundwater classes.")


def ind_gw_target(*_: object, **__: object) -> GenericScore:
    raise_not_implemented("Skipped for now: depends on Dutch groundwater classes.")


__all__ = ["calc_permeability", "ind_permeability", "ind_gw_recharge", "ind_gw_target"]
