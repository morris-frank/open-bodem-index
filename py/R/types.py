from __future__ import annotations

from dataclasses import dataclass
from enum import StrEnum
from typing import NewType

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
CompactionRiskText = NewType("CompactionRiskText", str)
"""Standardized textual subsoil compaction risk class."""


class AgriculturalSoilTypeCode(StrEnum):
    """OBIC agricultural soil type code used in `soils.obic`."""

    DUNE_SAND = "duinzand"
    COVER_SAND = "dekzand"
    SEA_CLAY = "zeeklei"
    RIVER_CLAY = "rivierklei"
    MEUSE_CLAY = "maasklei"
    VALLEY_SOIL = "dalgrond"
    PEATY_CLAY = "moerige_klei"
    PEAT = "veen"
    LOESS = "loess"


class NutrientSoilGroupCode(StrEnum):
    """Soil texture grouping used by nutrient formulas."""

    SAND = "zand"
    CLAY = "klei"
    PEAT = "veen"


class WorkabilitySoilGroupCode(StrEnum):
    """Soil grouping used by workability tables."""

    SAND = "zand"
    CLAY = "klei"
    PEAT = "veen"
    LOESS = "loess"


class CropNitrogenGroupCode(StrEnum):
    """Crop nitrogen grouping from `crops.obic`."""

    ARABLE = "akkerbouw"
    GRASS = "gras"


class CropCategoryCode(StrEnum):
    """Crop category from `crops.obic`."""

    ARABLE = "akkerbouw"
    GRASSLAND = "grasland"
    MAIZE = "mais"
    NATURE = "natuur"


class CropWaterStressCode(StrEnum):
    """Crop water-stress grouping from `crops.obic`."""

    POTATO = "aardappel"
    LEAFY_VEGETABLES = "bladgroenten"
    FLOWER_BULBS = "bloembollen"
    TREE_NURSERY = "boomteelt"
    CEREALS = "granen"
    GRASSLAND_WITH_RESEEDING = "grasland met herinzaai"
    GRASSLAND_WITHOUT_RESEEDING = "grasland zonder herinzaai"
    LARGE_FRUIT = "groot fruit"
    SMALL_FRUIT = "klein fruit"
    NATURE = "natuur"
    OTHER = "overig"
    OTHER_TREE_NURSERY = "overig boomteelt"
    SILAGE_MAIZE = "snijmais"
    SUGAR_BEET = "suikerbiet"
    WINTER_VEGETABLES = "wintergroenten"
    SUMMER_VEGETABLES = "zomergroenten"


class CropPhosphorusCode(StrEnum):
    """Crop phosphorus grouping from `crops.obic`."""

    ARABLE = "arable"
    GRASS = "gras"
    MAIZE = "mais"
    NATURE = "nature"


class SeasonYieldLossCode(StrEnum):
    """Yield-loss grouping from `season.obic`."""

    TREE_NURSERY = "boomteelt"
    GRASSLAND = "grasland"
    OTHER = "overig"
    PLANTED_VEGETABLES = "plant groenten"
    WINTER_CEREALS = "wintergranen"
    SOWN_VEGETABLES = "zaai groenten"
    SUMMER_CEREALS = "zomergranen"


class WaterRetentionKind(StrEnum):
    """Requested water retention output."""

    WILTING_POINT = "wilting point"
    FIELD_CAPACITY = "field capacity"
    WATER_HOLDING_CAPACITY = "water holding capacity"
    PLANT_AVAILABLE_WATER = "plant available water"
    KSAT = "Ksat"


class NutrientCode(StrEnum):
    """Nutrient code used in crop classification."""

    PHOSPHORUS = "P"
    POTASSIUM = "K"
    SULFUR = "S"


class RotationCropGroup(StrEnum):
    """Crop rotation grouping used by `calc_rotation_fraction`."""

    STARCH = "starch"
    POTATO = "potato"
    SUGAR_BEET = "sugarbeet"
    GRASS = "grass"
    MAIZE = "mais"
    ALFALFA = "alfalfa"
    CATCHCROP = "catchcrop"
    CEREAL = "cereal"
    CLOVER = "clover"
    NATURE = "nature"
    RAPESEED = "rapeseed"
    OTHER = "other"
    BREAK_CROP = "rustgewas"
    DEEP_BREAK_CROP = "rustgewasdiep"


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
class MakkinkRecord:
    crop_makkink: str
    month: MonthNumber
    year: int
    mcf: float
    crop_cover: int
