from __future__ import annotations

"""Shared type aliases, cached reference tables, and helpers used across mirrored modules."""

from csv import DictReader
from dataclasses import dataclass
from functools import cache
from math import exp, log
from pathlib import Path
from re import IGNORECASE, search
from typing import Literal, NewType, NoReturn

GrowthRate = NewType("GrowthRate", float)
"""Logistic steepness parameter."""
Midpoint = NewType("Midpoint", float)
"""Logistic center point."""
ShapeParameter = NewType("ShapeParameter", float)
"""Positive shape parameter used in asymmetric curves."""
GenericScore = NewType("GenericScore", float)
"""Generic score or index value."""
CationExchangeCapacityMmolcPerKg = NewType("CationExchangeCapacityMmolcPerKg", float)
"""Direct lab measurement of cation exchange capacity in mmol(+)/kg."""
OrganicMatterPct = NewType("OrganicMatterPct", float)
"""Loss-on-ignition organic matter percentage (%)"""
PotassiumOccupancyPct = NewType("PotassiumOccupancyPct", float)
"""Potassium share of the cation exchange complex (% of CEC)."""
CalciumOccupancyPct = NewType("CalciumOccupancyPct", float)
"""Calcium share of the cation exchange complex (% of CEC)."""
MagnesiumOccupancyPct = NewType("MagnesiumOccupancyPct", float)
"""Magnesium share of the cation exchange complex (% of CEC)."""
AggregateStabilityDistance = NewType("AggregateStabilityDistance", float)
"""Distance-based aggregate stability index on a 0-1 scale."""
ClayPct = NewType("ClayPct", float)
"""Clay fraction of the sample (%)"""
SandPct = NewType("SandPct", float)
"""Sand fraction of the sample (%)"""
SiltPct = NewType("SiltPct", float)
"""Silt fraction of the sample (%)"""
LoamPct = NewType("LoamPct", float)
"""Clay plus silt fraction within the mineral part (%)"""
BulkDensityKgPerM3 = NewType("BulkDensityKgPerM3", float)
"""Measured or estimated bulk density (kg/m3)."""
BulkDensityGPerCm3 = NewType("BulkDensityGPerCm3", float)
"""Bulk density used in hydraulic pedotransfer functions (g/cm3)."""
RootDepthM = NewType("RootDepthM", float)
"""Crop rooting depth used for stock calculation (m)."""
PhCaCl2 = NewType("PhCaCl2", float)
"""Soil pH measured in CaCl2."""
PressureHeadCm = NewType("PressureHeadCm", float)
"""Pressure head or suction expressed as cm water column."""
WaterContentFraction = NewType("WaterContentFraction", float)
"""Volumetric water content (cm3/cm3)."""
AlphaPerCm = NewType("AlphaPerCm", float)
"""Van Genuchten alpha parameter (1/cm)."""
NShape = NewType("NShape", float)
"""Van Genuchten n shape parameter."""
SandMedianUm = NewType("SandMedianUm", float)
"""Median size of the sand fraction (um)."""
PermeabilityCmPerDay = NewType("PermeabilityCmPerDay", float)
"""Topsoil permeability or hydraulic conductivity (cm/day)."""
PAlMgP2O5Per100G = NewType("PAlMgP2O5Per100G", float)
"""P-AL soil test value (mg P2O5 / 100 g)."""
PCaCl2MgPPerL = NewType("PCaCl2MgPPerL", float)
"""P extracted with CaCl2 (mg P / L)."""
PWaterMgP2O5PerL = NewType("PWaterMgP2O5PerL", float)
"""P extracted with water (mg P2O5 / L)."""
PhosphateIndex = NewType("PhosphateIndex", float)
"""Phosphate availability index."""
CropPlanFraction = NewType("CropPlanFraction", float)
"""Fraction of the crop plan occupied by a crop group on a 0-1 scale."""
MonthNumber = NewType("MonthNumber", int)
"""Month number using the calendar convention 1-12."""
PrecipitationSurplusMm = NewType("PrecipitationSurplusMm", float)
"""Annual precipitation surplus after crop evapotranspiration correction (mm)."""
OrganicNitrogenMgPerKg = NewType("OrganicNitrogenMgPerKg", float)
"""Total organic nitrogen content of the soil (mg N/kg)."""
PotentiallyMineralizableNitrogenMgPerKg = NewType("PotentiallyMineralizableNitrogenMgPerKg", float)
"""Potentially mineralizable nitrogen measured in the PMN test (mg N/kg)."""
CarbonNitrogenRatio = NewType("CarbonNitrogenRatio", float)
"""Carbon-to-nitrogen ratio of the soil organic matter (-)."""
OrganicCarbonKgPerHa = NewType("OrganicCarbonKgPerHa", float)
"""Organic carbon stock in the rooted layer (kg C/ha)."""
GrassAgeYears = NewType("GrassAgeYears", float)
"""Years since the current grass sward was established."""
PotassiumCaCl2MgPerKg = NewType("PotassiumCaCl2MgPerKg", float)
"""Potassium extracted with CaCl2 (mg K/kg)."""
MagnesiumCaCl2MgPerKg = NewType("MagnesiumCaCl2MgPerKg", float)
"""Magnesium extracted with CaCl2 (mg Mg/kg)."""
CopperCaCl2UgPerKg = NewType("CopperCaCl2UgPerKg", float)
"""Copper extracted with CaCl2 (ug Cu/kg)."""
ZincCaCl2UgPerKg = NewType("ZincCaCl2UgPerKg", float)
"""Zinc extracted with CaCl2 (ug Zn/kg)."""
ManganeseCaCl2UgPerKg = NewType("ManganeseCaCl2UgPerKg", float)
"""Manganese extracted with CaCl2 (ug Mn/kg)."""
CompostFrequencyYears = NewType("CompostFrequencyYears", float)
"""Average years between compost applications."""
GroundwaterDepthCm = NewType("GroundwaterDepthCm", float)
"""Groundwater depth below surface in centimeters."""
WorkingDepthCm = NewType("WorkingDepthCm", float)
"""Critical working or rooting depth in centimeters."""
RelativeSeasonLength = NewType("RelativeSeasonLength", float)
"""Share of the field season that is workable on a 0-1 scale."""
WaterStressPct = NewType("WaterStressPct", float)
"""Yield depression attributed to water stress (%)."""
BrpCropCode = NewType("BrpCropCode", int)
"""Dutch BRP crop or land-use code used in `crops.obic`."""
AgriculturalSoilTypeCode = NewType("AgriculturalSoilTypeCode", str)
"""OBIC agricultural soil type code used in `soils.obic`."""
SoilTypeNCode = NewType("SoilTypeNCode", str)
"""Soil texture grouping used by nutrient formulas, such as `zand` or `klei`."""
SoilTypeMCode = NewType("SoilTypeMCode", str)
"""Soil grouping used by workability tables, such as `zand`, `klei`, `veen`, or `loess`."""
CompactionRiskText = NewType("CompactionRiskText", str)
"""Standardized textual subsoil compaction risk class."""
CropGroup = Literal["arable", "grass", "maize", "nature"]
"""Generic crop group. Sugar beet uses 'arable'."""
WaterRetentionKind = Literal["wilting point", "field capacity", "water holding capacity", "plant available water", "Ksat"]
"""Requested water retention output."""
NutrientCode = Literal["P", "K", "S"]
"""Nutrient code used in crop classification."""
RotationCropGroup = Literal[
    "starch",
    "potato",
    "sugarbeet",
    "grass",
    "mais",
    "alfalfa",
    "catchcrop",
    "cereal",
    "clover",
    "nature",
    "rapeseed",
    "other",
    "rustgewas",
    "rustgewasdiep",
]
"""Crop rotation grouping used by `calc_rotation_fraction`."""


@dataclass(frozen=True)
class HydraulicParameters:
    """Hydraulic parameters returned by the Wosten 2001 pedotransfer function."""

    bulk_density_g_per_cm3: BulkDensityGPerCm3
    theta_r: WaterContentFraction
    theta_s: WaterContentFraction
    alpha_per_cm: AlphaPerCm
    n_shape: NShape
    ksat_cm_per_day: PermeabilityCmPerDay
    l_shape: float


@dataclass(frozen=True)
class CropRecord:
    code: BrpCropCode
    name: str
    waterstress: str
    intensity: str
    eos: float
    eos_residue: float
    category: str
    rotation: str
    crumbleability_group: int
    phosphate_group: str
    sealing_group: str
    crop_n: str
    crop_k: str
    measure: str
    season: str
    makkink: str


@dataclass(frozen=True)
class SoilRecord:
    code: AgriculturalSoilTypeCode
    soiltype_ph: int
    soiltype_n: SoilTypeNCode
    soiltype_m: SoilTypeMCode


@dataclass(frozen=True)
class WeatherRecord:
    month: int
    temperature_mean: float
    precipitation_mean: float
    et_mean: float


@dataclass(frozen=True)
class CrumbleabilityRecord:
    crop_group: int
    lower: float
    upper: float


@dataclass(frozen=True)
class PhDeltaRecord:
    table: str
    lutum_low: float | None
    lutum_high: float | None
    om_low: float
    om_high: float
    potato_low: float | None
    potato_high: float | None
    sugarbeet_low: float | None
    sugarbeet_high: float | None
    ph_optimum: float


@dataclass(frozen=True)
class SeasonRecord:
    landuse: str
    req_days_pre_glg: int
    req_days_post_glg: int
    total_days: int
    derving: str
    soiltype_m: SoilTypeMCode


@dataclass(frozen=True)
class MakkinkRecord:
    crop_makkink: str
    month: MonthNumber
    year: int
    mcf: float
    crop_cover: int


def raise_not_implemented(reason: str) -> NoReturn:
    """Raise a short consistent not-implemented error."""

    raise NotImplementedError(reason)


def _data_dir() -> Path:
    return Path(__file__).resolve().parents[2] / "data"


def _as_float(value: str) -> float:
    return float(value)


def _as_int(value: str) -> int:
    return int(value)


def _as_optional_float(value: str) -> float | None:
    return None if value == "" else float(value)


def interp_clamped(x: float, xp: tuple[float, ...], fp: tuple[float, ...]) -> float:
    """Linearly interpolate while clamping outside the lookup domain."""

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


def normalize_mineral_fractions(clay_pct: ClayPct, sand_pct: SandPct, silt_pct: SiltPct) -> tuple[ClayPct, SandPct, SiltPct]:
    """Scale clay, sand, and silt to the mineral fraction sum used in the R code."""

    mineral_total = clay_pct + sand_pct + silt_pct
    assert mineral_total > 0.0, "Texture fractions must sum to more than zero."
    return (
        ClayPct(clay_pct * 100.0 / mineral_total),
        SandPct(sand_pct * 100.0 / mineral_total),
        SiltPct(silt_pct * 100.0 / mineral_total),
    )


def evaluate_logistic(
    value: float,
    growth_rate: GrowthRate,
    midpoint: Midpoint,
    shape: ShapeParameter,
    increasing: bool = True,
) -> float:
    """Evaluate the generalized logistic curve used throughout the R package."""

    assert shape > 0.0, "shape must be positive."
    lower_asymptote, upper_asymptote = (0.0, 1.0) if increasing else (1.0, 0.0)
    return lower_asymptote + ((upper_asymptote - lower_asymptote) / (1.0 + exp(-growth_rate * (value - midpoint))) ** (1.0 / shape))


def evaluate_parabolic(value: float, plateau_start: float) -> float:
    """Evaluate the parabolic scoring curve with a flat optimum plateau."""

    assert plateau_start > 0.0, "plateau_start must be positive."
    if value >= plateau_start:
        return 1.0
    score = 1.0 - ((value - plateau_start) ** 2) / (plateau_start**2)
    return max(0.0, score)


def cf_ind_importance(score: GenericScore) -> float:
    """Weight lower scores more strongly when combining indicators."""

    assert score >= 0.0, "score must be non-negative."
    return 1.0 / (score + 0.2)


def pf_curve(
    pressure_head_cm: PressureHeadCm,
    theta_r: WaterContentFraction,
    theta_s: WaterContentFraction,
    alpha_per_cm: AlphaPerCm,
    n_shape: NShape,
) -> WaterContentFraction:
    """Evaluate the Van Genuchten water retention curve."""

    assert 0.0 <= theta_r <= 1.0
    assert 0.0 <= theta_s <= 1.0
    assert theta_r <= theta_s
    assert alpha_per_cm > 0.0
    assert n_shape > 1.0
    return WaterContentFraction(
        theta_r + (theta_s - theta_r) / (1.0 + abs(alpha_per_cm * pressure_head_cm) ** n_shape) ** (1.0 - 1.0 / n_shape)
    )


def ptf_wosten_2001(
    clay_pct: ClayPct,
    loam_pct: LoamPct,
    organic_matter_pct: OrganicMatterPct,
    sand_median_um: SandMedianUm = SandMedianUm(150.0),
    is_topsoil: bool = True,
) -> HydraulicParameters:
    """Estimate hydraulic parameters from texture and organic matter using Wosten 2001."""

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
        bulk_density = 1.0 / (0.6117 + 0.003601 * clay_pct + 0.002172 * organic_matter_pct**2 + 0.01715 * log(organic_matter_pct))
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
        l_shape = ((exp(0.102 + 0.0222 * clay_pct - 0.043 * bulk_density * clay_pct) - 1.0) * 10.0) / (
            1.0 + exp(0.102 + 0.0222 * clay_pct - 0.043 * bulk_density * clay_pct)
        )
        n_shape = exp(-0.235 + 0.972 / bulk_density - 0.7743 * log(clay_pct) - 0.3154 * log(organic_matter_pct) + 0.0678 * bulk_density * organic_matter_pct) + 1.0
    return HydraulicParameters(
        bulk_density_g_per_cm3=BulkDensityGPerCm3(bulk_density),
        theta_r=WaterContentFraction(0.01),
        theta_s=WaterContentFraction(theta_s),
        alpha_per_cm=AlphaPerCm(alpha),
        n_shape=NShape(n_shape),
        ksat_cm_per_day=PermeabilityCmPerDay(ksat),
        l_shape=l_shape,
    )


def matches_pattern(text: str, pattern: str) -> bool:
    """Return whether the case-insensitive regex matches the text."""

    return search(pattern, text, IGNORECASE) is not None


@cache
def load_crops_obic() -> dict[BrpCropCode, CropRecord]:
    """Load and cache `crops.obic.csv` as a code-indexed mapping."""

    records: dict[BrpCropCode, CropRecord] = {}
    with (_data_dir() / "crops.obic.csv").open() as handle:
        for row in DictReader(handle):
            code = BrpCropCode(_as_int(row["crop_code"]))
            records[code] = CropRecord(
                code=code,
                name=row["crop_name"],
                waterstress=row["crop_waterstress"],
                intensity=row["crop_intensity"],
                eos=_as_float(row["crop_eos"]),
                eos_residue=_as_float(row["crop_eos_residue"]),
                category=row["crop_category"],
                rotation=row["crop_rotation"],
                crumbleability_group=_as_int(row["crop_crumbleability"]),
                phosphate_group=row["crop_phosphate"],
                sealing_group=row["crop_sealing"],
                crop_n=row["crop_n"],
                crop_k=row["crop_k"],
                measure=row["crop_measure"],
                season=row["crop_season"],
                makkink=row["crop_makkink"],
            )
    return records


@cache
def load_soils_obic() -> dict[AgriculturalSoilTypeCode, SoilRecord]:
    """Load and cache `soils.obic.csv` as a code-indexed mapping."""

    records: dict[AgriculturalSoilTypeCode, SoilRecord] = {}
    with (_data_dir() / "soils.obic.csv").open() as handle:
        for row in DictReader(handle):
            code = AgriculturalSoilTypeCode(row["soiltype"])
            records[code] = SoilRecord(
                code=code,
                soiltype_ph=_as_int(row["soiltype.ph"]),
                soiltype_n=SoilTypeNCode(row["soiltype.n"]),
                soiltype_m=SoilTypeMCode(row["soiltype.m"]),
            )
    return records


@cache
def load_weather_obic() -> dict[int, WeatherRecord]:
    """Load and cache `weather.obic.csv` by month."""

    records: dict[int, WeatherRecord] = {}
    with (_data_dir() / "weather.obic.csv").open() as handle:
        for row in DictReader(handle):
            month = _as_int(row["month"])
            records[month] = WeatherRecord(
                month=month,
                temperature_mean=_as_float(row["A_TEMP_MEAN"]),
                precipitation_mean=_as_float(row["A_PREC_MEAN"]),
                et_mean=_as_float(row["A_ET_MEAN"]),
            )
    return records


@cache
def load_crops_makkink() -> dict[str, dict[int, float]]:
    """Load and cache `crops.makkink.csv` keyed by crop makkink class."""

    records: dict[str, dict[int, float]] = {}
    with (_data_dir() / "crops.makkink.csv").open() as handle:
        for row in DictReader(handle):
            records[row["crop_makkink"]] = {month: _as_float(row[str(month)]) for month in range(1, 13)}
    return records


@cache
def load_eval_crumbleability() -> dict[int, CrumbleabilityRecord]:
    """Load and cache crumbleability score windows by crop group."""

    records: dict[int, CrumbleabilityRecord] = {}
    with (_data_dir() / "eval.crumbleability.csv").open() as handle:
        for row in DictReader(handle):
            crop_group = _as_int(row["crop_group"])
            records[crop_group] = CrumbleabilityRecord(
                crop_group=crop_group,
                lower=_as_float(row["lower"]),
                upper=_as_float(row["upper"]),
            )
    return records


@cache
def load_tbl_ph_delta() -> tuple[PhDeltaRecord, ...]:
    """Load and cache the pH optimum lookup rows."""

    records: list[PhDeltaRecord] = []
    with (_data_dir() / "tbl.ph.delta.csv").open() as handle:
        for row in DictReader(handle):
            records.append(
                PhDeltaRecord(
                    table=row["table"],
                    lutum_low=_as_optional_float(row["lutum.low"]),
                    lutum_high=_as_optional_float(row["lutum.high"]),
                    om_low=_as_float(row["om.low"]),
                    om_high=_as_float(row["om.high"]),
                    potato_low=_as_optional_float(row["potato.low"]),
                    potato_high=_as_optional_float(row["potato.high"]),
                    sugarbeet_low=_as_optional_float(row["sugarbeet.low"]),
                    sugarbeet_high=_as_optional_float(row["sugarbeet.high"]),
                    ph_optimum=_as_float(row["ph.optimum"]),
                )
            )
    return tuple(records)


@cache
def load_season_obic() -> dict[tuple[str, SoilTypeMCode], SeasonRecord]:
    """Load and cache `season.obic.csv` by land use and soil group."""

    records: dict[tuple[str, SoilTypeMCode], SeasonRecord] = {}
    with (_data_dir() / "season.obic.csv").open() as handle:
        for row in DictReader(handle):
            soiltype_m = SoilTypeMCode(row["soiltype.m"])
            records[(row["landuse"], soiltype_m)] = SeasonRecord(
                landuse=row["landuse"],
                req_days_pre_glg=_as_int(row["req_days_pre_glg"]),
                req_days_post_glg=_as_int(row["req_days_post_glg"]),
                total_days=_as_int(row["total_days"]),
                derving=row["derving"],
                soiltype_m=soiltype_m,
            )
    return records


def crop_record(crop_code: BrpCropCode) -> CropRecord:
    """Return the cached crop record for a Dutch BRP crop code."""

    records = load_crops_obic()
    assert crop_code in records, "Unknown Dutch BRP crop code."
    return records[crop_code]


def soil_record(soil_code: AgriculturalSoilTypeCode) -> SoilRecord:
    """Return the cached soil record for an OBIC agricultural soil type code."""

    records = load_soils_obic()
    assert soil_code in records, "Unknown OBIC agricultural soil type code."
    return records[soil_code]
