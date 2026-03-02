from __future__ import annotations

from dataclasses import dataclass
from math import exp, log, sqrt
from typing import Literal

CropGroup = Literal["arable", "grass", "maize", "nature"]


@dataclass(frozen=True)
class HydraulicParameters:
    bulk_density_g_per_cm3: float
    theta_r: float
    theta_s: float
    alpha_per_cm: float
    n_shape: float
    ksat_cm_per_day: float
    l_shape: float


def _interp_clamped(x: float, xp: tuple[float, ...], fp: tuple[float, ...]) -> float:
    assert len(xp) == len(fp) and len(xp) >= 2
    assert all(left < right for left, right in zip(xp, xp[1:]))
    if x <= xp[0]:
        return fp[0]
    if x >= xp[-1]:
        return fp[-1]
    for left_x, right_x, left_y, right_y in zip(xp, xp[1:], fp, fp[1:]):
        if left_x <= x <= right_x:
            fraction = (x - left_x) / (right_x - left_x)
            return left_y + fraction * (right_y - left_y)
    raise AssertionError("Interpolation failed.")


def _normalize_mineral_fractions(clay_pct: float, sand_pct: float, silt_pct: float) -> tuple[float, float, float]:
    mineral_total = clay_pct + sand_pct + silt_pct
    assert mineral_total > 0.0, "Texture fractions must sum to more than zero."
    return (
        clay_pct * 100.0 / mineral_total,
        sand_pct * 100.0 / mineral_total,
        silt_pct * 100.0 / mineral_total,
    )


def evaluate_logistic(
    value: float,
    growth_rate: float,
    midpoint: float,
    shape: float,
    increasing: bool = True,
) -> float:
    assert shape > 0.0, "shape must be positive."
    lower_asymptote, upper_asymptote = (0.0, 1.0) if increasing else (1.0, 0.0)
    return lower_asymptote + (
        (upper_asymptote - lower_asymptote)
        / (1.0 + exp(-growth_rate * (value - midpoint))) ** (1.0 / shape)
    )


def evaluate_parabolic(value: float, plateau_start: float) -> float:
    assert plateau_start > 0.0, "plateau_start must be positive."
    if value >= plateau_start:
        return 1.0
    score = 1.0 - ((value - plateau_start) ** 2) / (plateau_start**2)
    return max(0.0, score)


def cf_ind_importance(score: float) -> float:
    assert score >= 0.0, "score must be non-negative."
    return 1.0 / (score + 0.2)


def calc_cec(cation_exchange_capacity_mmolc_per_kg: float) -> float:
    assert 0.0 <= cation_exchange_capacity_mmolc_per_kg <= 1000.0
    return cation_exchange_capacity_mmolc_per_kg


def ind_cec(cec_index: float) -> float:
    assert 0.0 <= cec_index <= 1000.0
    return min(cec_index * 0.01, 1.0)


def calc_aggregate_stability(
    is_sandy_soil: bool,
    organic_matter_pct: float,
    potassium_occupancy_pct: float,
    calcium_occupancy_pct: float,
    magnesium_occupancy_pct: float,
) -> float:
    assert 0.0 <= organic_matter_pct <= 100.0
    assert 0.0 <= potassium_occupancy_pct <= 50.0
    assert 0.0 <= calcium_occupancy_pct <= 400.0
    assert 0.0 <= magnesium_occupancy_pct <= 50.0
    calcium_target = 80.0 if is_sandy_soil else 85.0
    distance = sqrt(
        (calcium_occupancy_pct - calcium_target) ** 2
        + (magnesium_occupancy_pct - 8.0) ** 2
        + (potassium_occupancy_pct - 3.5) ** 2
    ) / 125.0
    if organic_matter_pct > 25.0:
        return 0.0
    return min(1.0, distance)


def ind_aggregate_stability(aggregate_stability_distance: float) -> float:
    assert 0.0 <= aggregate_stability_distance <= 1.0
    return 1.0 - aggregate_stability_distance


def calc_bulk_density(
    organic_matter_pct: float,
    clay_pct: float | None = None,
    is_clay_like_soil: bool | None = None,
) -> float:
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


def calc_organic_carbon(
    organic_matter_pct: float,
    bulk_density_kg_per_m3: float,
    root_depth_m: float,
) -> float:
    assert 0.0 <= organic_matter_pct <= 100.0
    assert 100.0 <= bulk_density_kg_per_m3 <= 1900.0
    assert 0.0 <= root_depth_m <= 2.0
    area_per_hectare_m2 = 10_000.0
    organic_matter_fraction = organic_matter_pct / 100.0
    return 0.58 * organic_matter_fraction * area_per_hectare_m2 * root_depth_m * bulk_density_kg_per_m3


def calc_crumbleability(organic_matter_pct: float, clay_pct: float, ph_cacl2: float) -> float:
    assert 0.0 <= organic_matter_pct <= 100.0
    assert 0.0 <= clay_pct <= 100.0
    assert 0.0 <= ph_cacl2 <= 14.0
    clay_points = (4.0, 10.0, 17.0, 24.0, 30.0, 40.0, 100.0)
    base_points = (10.0, 9.0, 8.0, 6.5, 5.0, 3.5, 1.0)
    om_corr_points = (0.0, 0.06, 0.09, 0.12, 0.25, 0.35, 0.46)
    ph_corr_points = (0.0, 0.0, 0.15, 0.3, 0.7, 1.0, 1.5)
    base_value = _interp_clamped(clay_pct, clay_points, base_points)
    om_correction = _interp_clamped(clay_pct, clay_points, om_corr_points)
    ph_correction = 0.0 if ph_cacl2 >= 7.0 else _interp_clamped(clay_pct, clay_points, ph_corr_points)
    crumbleability = base_value + om_correction * organic_matter_pct - ph_correction * max(0.0, 7.0 - ph_cacl2)
    return min(10.0, max(1.0, crumbleability))


def calc_sealing_risk(organic_matter_pct: float, clay_pct: float) -> float:
    assert 0.0 <= organic_matter_pct <= 100.0
    assert 0.0 <= clay_pct <= 100.0
    clay_points = (4.0, 6.0, 9.0, 10.0, 17.0, 25.0, 30.0, 100.0)
    base_points = (7.0, 6.0, 3.0, 2.0, 4.0, 8.0, 9.0, 10.0)
    om_corr_points = (0.4, 0.6, 0.8, 1.0, 0.7, 0.4, 0.3, 0.0)
    base_value = _interp_clamped(clay_pct, clay_points, base_points)
    om_correction = _interp_clamped(clay_pct, clay_points, om_corr_points)
    return min(10.0, base_value + om_correction * organic_matter_pct)


def ind_resistance(organic_matter_pct: float) -> float:
    assert 0.0 <= organic_matter_pct <= 100.0
    return evaluate_logistic(organic_matter_pct, growth_rate=1.2, midpoint=1.7, shape=0.4)


def pf_curve(
    pressure_head_cm: float,
    theta_r: float,
    theta_s: float,
    alpha_per_cm: float,
    n_shape: float,
) -> float:
    assert 0.0 <= theta_r <= 1.0
    assert 0.0 <= theta_s <= 1.0
    assert theta_r <= theta_s
    assert alpha_per_cm > 0.0
    assert n_shape > 1.0
    return theta_r + (theta_s - theta_r) / (1.0 + abs(alpha_per_cm * pressure_head_cm) ** n_shape) ** (
        1.0 - 1.0 / n_shape
    )


def ptf_wosten_2001(
    clay_pct: float,
    loam_pct: float,
    organic_matter_pct: float,
    sand_median_um: float = 150.0,
    is_topsoil: bool = True,
) -> HydraulicParameters:
    assert 0.0 <= clay_pct <= 100.0
    assert 0.0 < loam_pct <= 100.0
    assert 0.0 < organic_matter_pct <= 100.0
    assert 0.0 < sand_median_um <= 2000.0
    topsoil = 1.0 if is_topsoil else 0.0
    if clay_pct < 8.0:
        bulk_density = 1.0 / (
            -7.58
            + 0.01791 * organic_matter_pct
            + 0.0326 * topsoil
            - 0.00338 * sand_median_um
            + 0.00003937 * loam_pct**2
            + 157.7 / sand_median_um
            + 1.522 * log(sand_median_um)
        )
        theta_s = (
            -35.7
            - 0.1843 * bulk_density
            - 0.03576 * sand_median_um
            + 0.0000261 * sand_median_um**2
            - 0.0564 / loam_pct
            + 0.008 / organic_matter_pct
            + 496.0 / sand_median_um
            + 0.02244 * log(organic_matter_pct)
            + 7.56 * log(sand_median_um)
        )
        ksat = exp(
            45.8
            - 14.34 * bulk_density
            + 0.001481 * loam_pct**2
            - 27.5 / bulk_density
            - 0.891 * log(loam_pct)
            - 0.34 * log(organic_matter_pct)
        )
        alpha = exp(
            13.66
            - 5.91 * bulk_density
            - 0.172 * topsoil
            + 0.003248 * sand_median_um
            - 11.89 / bulk_density
            - 2.121 / loam_pct
            - 0.3742 * log(loam_pct)
        )
        logistic_term = exp(
            -76.4
            - 0.097 * loam_pct
            + 59.6 * bulk_density
            + 0.0332 * sand_median_um
            - 13.45 * bulk_density**2
            + 0.001127 * loam_pct**2
            + 0.00431 * organic_matter_pct**2
            - 0.0000399 * sand_median_um**2
            + 40.8 / bulk_density
            + 2.364 / loam_pct
            + 1.014 * log(loam_pct)
        )
        l_shape = (2.0 * logistic_term - 2.0) / (1.0 + logistic_term)
        n_shape = exp(
            -1.057
            + 0.1003 * organic_matter_pct
            + 1.119 * bulk_density
            + 0.000764 * loam_pct**2
            - 0.1397 / organic_matter_pct
            - 57.2 / sand_median_um
            - 0.557 * log(organic_matter_pct)
            - 0.02997 * bulk_density * loam_pct
        ) + 1.0
    else:
        bulk_density = 1.0 / (
            0.6117 + 0.003601 * clay_pct + 0.002172 * organic_matter_pct**2 + 0.01715 * log(organic_matter_pct)
        )
        theta_s = 0.6311 + 0.003383 * clay_pct - 0.09699 * bulk_density**2 - 0.00204 * bulk_density * clay_pct
        ksat = exp(
            -42.6
            + 8.71 * organic_matter_pct
            + 61.9 * bulk_density
            - 20.79 * bulk_density**2
            - 0.2107 * organic_matter_pct**2
            - 0.01622 * clay_pct * organic_matter_pct
            - 5.382 * bulk_density * organic_matter_pct
        )
        alpha = exp(
            -19.13
            + 0.812 * organic_matter_pct
            + 23.4 * bulk_density
            - 8.16 * bulk_density**2
            + 0.423 / organic_matter_pct
            + 2.388 * log(organic_matter_pct)
            - 1.338 * bulk_density * organic_matter_pct
        )
        l_shape = (
            (exp(0.102 + 0.0222 * clay_pct - 0.043 * bulk_density * clay_pct) - 1.0)
            * 10.0
            / (1.0 + exp(0.102 + 0.0222 * clay_pct - 0.043 * bulk_density * clay_pct))
        )
        n_shape = exp(
            -0.235
            + 0.972 / bulk_density
            - 0.7743 * log(clay_pct)
            - 0.3154 * log(organic_matter_pct)
            + 0.0678 * bulk_density * organic_matter_pct
        ) + 1.0
    return HydraulicParameters(
        bulk_density_g_per_cm3=bulk_density,
        theta_r=0.01,
        theta_s=theta_s,
        alpha_per_cm=alpha,
        n_shape=n_shape,
        ksat_cm_per_day=ksat,
        l_shape=l_shape,
    )


def calc_permeability(clay_pct: float, sand_pct: float, silt_pct: float, organic_matter_pct: float) -> float:
    assert 0.0 <= clay_pct <= 100.0
    assert 0.0 <= sand_pct <= 100.0
    assert 0.0 <= silt_pct <= 100.0
    assert 0.0 < organic_matter_pct <= 100.0
    normalized_clay, _, normalized_silt = _normalize_mineral_fractions(clay_pct, sand_pct, silt_pct)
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


def ind_permeability(permeability_cm_per_day: float) -> float:
    assert permeability_cm_per_day >= 0.0
    return evaluate_logistic(permeability_cm_per_day, growth_rate=0.08, midpoint=50.0, shape=0.4)


def calc_phosphate_availability(
    crop_group: CropGroup,
    p_al_mg_p2o5_per_100g: float | None = None,
    p_cacl2_mg_p_per_l: float | None = None,
    p_water_mg_p2o5_per_l: float | None = None,
) -> float:
    assert crop_group in {"arable", "grass", "maize", "nature"}
    if crop_group in {"grass", "maize"}:
        assert p_al_mg_p2o5_per_100g is not None
        assert p_cacl2_mg_p_per_l is not None
        assert 1.0 <= p_al_mg_p2o5_per_100g <= 250.0
        assert 0.1 <= p_cacl2_mg_p_per_l <= 100.0
    if crop_group == "arable":
        assert p_water_mg_p2o5_per_l is not None
        assert 1.0 <= p_water_mg_p2o5_per_l <= 250.0
    if crop_group == "grass":
        value = log(p_cacl2_mg_p_per_l) * (-0.0114 * p_al_mg_p2o5_per_100g + 2.5) + 0.0251 * p_cacl2_mg_p_per_l + 2.0
        return max(0.0, value)
    if crop_group == "maize":
        return p_cacl2_mg_p_per_l + 0.05 * (p_al_mg_p2o5_per_100g / p_cacl2_mg_p_per_l)
    if crop_group == "arable":
        return p_water_mg_p2o5_per_l * 0.1
    return 0.0


def ind_phosphate_availability(phosphate_index: float) -> float:
    assert 0.0 <= phosphate_index <= 100.0
    return evaluate_logistic(phosphate_index, growth_rate=1.3, midpoint=1.3, shape=0.35)
