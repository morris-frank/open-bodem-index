from __future__ import annotations

from dataclasses import dataclass
from typing import Literal, NewType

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
