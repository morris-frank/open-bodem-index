# Python Soil Functions

The Python mirror lives under [`py/R`](/Users/mfr/code/soilytix/Open-Bodem-Index-Calculator/py/R). File stems match the R source tree. Implemented files contain native Python functions. Skipped files raise `NotImplementedError` with a short reason in-place.

Shared aliases and dataclasses live in [`py/R/types.py`](/Users/mfr/code/soilytix/Open-Bodem-Index-Calculator/py/R/types.py#L1). Shared math and utility logic lives in [`py/R/state_shared.py`](/Users/mfr/code/soilytix/Open-Bodem-Index-Calculator/py/R/state_shared.py#L1). Cached dataset loaders live in [`py/R/data.py`](/Users/mfr/code/soilytix/Open-Bodem-Index-Calculator/py/R/data.py#L1).

Runtime dependencies: none. [`py/requirements.txt`](/Users/mfr/code/soilytix/Open-Bodem-Index-Calculator/py/requirements.txt#L1) stays empty.

## Cached Reference Data

These CSV-backed loaders are cached with `functools.cache` because the functions are called repeatedly with scalar inputs:

| Loader | Source CSV | Used by |
| --- | --- | --- |
| `load_crops_obic()` | `data/crops.obic.csv` | crop lookup, phosphorus, pH, K, Mg, N, SOM, workability, rotation |
| `load_soils_obic()` | `data/soils.obic.csv` | crop classification, pH, K, Mg, PMN, N, workability |
| `load_weather_obic()` | `data/weather.obic.csv` | precipitation surplus |
| `load_crops_makkink()` | `data/crops.makkink.csv` | Makkink profile, precipitation surplus |
| `load_tbl_ph_delta()` | `data/tbl.ph.delta.csv` | pH optimum delta |
| `load_eval_crumbleability()` | `data/eval.crumbleability.csv` | crumbleability indicator |
| `load_season_obic()` | `data/season.obic.csv` | workability |
| `load_crop_names()` | `data/crop_names.csv` | English crop-name lookup with Dutch check name |
| `load_recom_obic()` | `data/recom.obic.csv` | measure ranking from indicator score columns |
| `load_recom_obic_bkp()` | `data/recom.obic_bkp.csv` | BKP-style recommendation texts from indicator score columns |

## Implemented Files

| Python file | Functions now implemented | Why it matters |
| --- | --- | --- |
| [`evaluate.py`](/Users/mfr/code/soilytix/Open-Bodem-Index-Calculator/py/R/evaluate.py#L1) | `evaluate_logistic`, `evaluate_parabolic`, `cf_ind_importance` | Shared scoring kernels. |
| [`bulk_density.py`](/Users/mfr/code/soilytix/Open-Bodem-Index-Calculator/py/R/bulk_density.py#L1) | `calc_bulk_density` | Common physical input used downstream. |
| [`organic_carbon.py`](/Users/mfr/code/soilytix/Open-Bodem-Index-Calculator/py/R/organic_carbon.py#L1) | `calc_organic_carbon` | Converts lab OM plus density into stock. |
| [`cec.py`](/Users/mfr/code/soilytix/Open-Bodem-Index-Calculator/py/R/cec.py#L1) | `calc_cec`, `calc_aggregate_stability`, `ind_cec`, `ind_aggregate_stability` | Generic chemistry and structure. |
| [`crumbleability.py`](/Users/mfr/code/soilytix/Open-Bodem-Index-Calculator/py/R/crumbleability.py#L1) | `calc_crumbleability`, `ind_crumbleability` | Seedbed quality; high sugar beet relevance. |
| [`sealing.py`](/Users/mfr/code/soilytix/Open-Bodem-Index-Calculator/py/R/sealing.py#L1) | `calc_sealing_risk`, `ind_sealing` | Emergence risk after rainfall. |
| [`resistance.py`](/Users/mfr/code/soilytix/Open-Bodem-Index-Calculator/py/R/resistance.py#L1) | `ind_resistance` | Simple resilience score from OM. |
| [`waterretention.py`](/Users/mfr/code/soilytix/Open-Bodem-Index-Calculator/py/R/waterretention.py#L1) | `calc_waterretention`, `ind_waterretention`, `pf_curve`, `ptf_wosten_2001` | Water supply and conductivity from texture plus OM. |
| [`groundwater_recharge.py`](/Users/mfr/code/soilytix/Open-Bodem-Index-Calculator/py/R/groundwater_recharge.py#L1) | `calc_permeability`, `ind_permeability` | Infiltration and drainage potential. |
| [`crop_classification.py`](/Users/mfr/code/soilytix/Open-Bodem-Index-Calculator/py/R/crop_classification.py#L1) | `calc_cropclass` | Crop nutrient sensitivity classes from cached crop and soil tables. |
| [`root_depth.py`](/Users/mfr/code/soilytix/Open-Bodem-Index-Calculator/py/R/root_depth.py#L1) | `calc_root_depth` | Simple crop property lookup. |
| [`grass_age.py`](/Users/mfr/code/soilytix/Open-Bodem-Index-Calculator/py/R/grass_age.py#L1) | `calc_grass_age` | Needed by nitrogen supply on grassland. |
| [`crop_rotation.py`](/Users/mfr/code/soilytix/Open-Bodem-Index-Calculator/py/R/crop_rotation.py#L1) | `calc_rotation_fraction` | Reusable crop-plan fractions. |
| [`makkink.py`](/Users/mfr/code/soilytix/Open-Bodem-Index-Calculator/py/R/makkink.py#L1) | `calc_makkink` | Monthly crop evapotranspiration factors. |
| [`precipitation_surplus.py`](/Users/mfr/code/soilytix/Open-Bodem-Index-Calculator/py/R/precipitation_surplus.py#L1) | `calc_psp`, `ind_psp` | Weather-based wetness pressure. |
| [`phosphate_availability.py`](/Users/mfr/code/soilytix/Open-Bodem-Index-Calculator/py/R/phosphate_availability.py#L1) | `calc_phosphate_availability`, `ind_phosphate_availability` | Uses explicit BRP crop code and crop lookup. |
| [`ph.py`](/Users/mfr/code/soilytix/Open-Bodem-Index-Calculator/py/R/ph.py#L1) | `calc_ph_delta`, `ind_ph` | Uses the pH optimum table and crop-plan fractions. |
| [`potassium.py`](/Users/mfr/code/soilytix/Open-Bodem-Index-Calculator/py/R/potassium.py#L1) | `calc_potassium_availability`, `ind_potassium` | Crop and soil-type-specific K supply. |
| [`magnesium.py`](/Users/mfr/code/soilytix/Open-Bodem-Index-Calculator/py/R/magnesium.py#L1) | `calc_magnesium_availability`, `ind_magnesium` | Crop and soil-type-specific Mg supply. |
| [`metals.py`](/Users/mfr/code/soilytix/Open-Bodem-Index-Calculator/py/R/metals.py#L1) | `calc_copper_availability`, `calc_zinc_availability`, `ind_copper`, `ind_zinc` | Minor nutrients, lower sugar beet priority but still generic. |
| [`nitrogen.py`](/Users/mfr/code/soilytix/Open-Bodem-Index-Calculator/py/R/nitrogen.py#L1) | `calc_nlv`, `ind_nitrogen` | Soil N supplying capacity. |
| [`pmn.py`](/Users/mfr/code/soilytix/Open-Bodem-Index-Calculator/py/R/pmn.py#L1) | `calc_pmn`, `ind_pmn` | PMN normalization by crop and soil type. |
| [`sombalance.py`](/Users/mfr/code/soilytix/Open-Bodem-Index-Calculator/py/R/sombalance.py#L1) | `calc_sombalance` | Organic matter balance with crop and manure assumptions. |
| [`workability.py`](/Users/mfr/code/soilytix/Open-Bodem-Index-Calculator/py/R/workability.py#L1) | `calc_workability`, `ind_workability` | Uses crop season and soil work window tables. |
| [`compaction.py`](/Users/mfr/code/soilytix/Open-Bodem-Index-Calculator/py/R/compaction.py#L1) | `ind_compaction` | Simple mapped text class. |
| [`obic_format_inputs.py`](/Users/mfr/code/soilytix/Open-Bodem-Index-Calculator/py/R/obic_format_inputs.py#L1) | `format_soilcompaction` | Shared input normalization helper. |
| [`obic_recommendations.py`](/Users/mfr/code/soilytix/Open-Bodem-Index-Calculator/py/R/obic_recommendations.py#L1) | `adapt_field_scores_for_recommendations`, `obic_evalmeasure`, `obic_recommendations`, `obic_recommendations_bkp` | Reimplemented from rule tables only; includes an adapter from the current English Python score names to exact `I_*` recommendation columns, and degrades gracefully when indicator coverage is partial. |
| [`helpers.py`](/Users/mfr/code/soilytix/Open-Bodem-Index-Calculator/py/R/helpers.py#L1) | `find_crop_code_by_english_name`, `run_geojson_obic_pipeline`, `match_geojson_properties`, `load_property_aliases` | Fuzzy crop-name lookup plus a GeoJSON batch helper that maps input properties onto the official OBIC measurement columns from `column_description.obic.csv`, writes matched and unmatched reports with English descriptions and units, computes all reachable scalar outputs, and exports recommendations separately. |
| [`wateravailability.py`](/Users/mfr/code/soilytix/Open-Bodem-Index-Calculator/py/R/wateravailability.py#L1) | `ind_waterstressindex` | Indicator only; calculation stays skipped. |
| [`winderodibility.py`](/Users/mfr/code/soilytix/Open-Bodem-Index-Calculator/py/R/winderodibility.py#L1) | `calc_winderodibility`, `ind_winderodibility` | Simple structural erosion proxy. |

## Still Skipped

The remaining mirrored files are still stubbed for one of three reasons:

| Reason | Typical files | Why skipped |
| --- | --- | --- |
| `location-specific` | [`wateravailability.py`](/Users/mfr/code/soilytix/Open-Bodem-Index-Calculator/py/R/wateravailability.py#L1), [`nretention.py`](/Users/mfr/code/soilytix/Open-Bodem-Index-Calculator/py/R/nretention.py#L1), [`nitrogen_efficiency.py`](/Users/mfr/code/soilytix/Open-Bodem-Index-Calculator/py/R/nitrogen_efficiency.py#L1), [`sulfur.py`](/Users/mfr/code/soilytix/Open-Bodem-Index-Calculator/py/R/sulfur.py#L1) | Depend on Dutch HELP codes, Dutch groundwater classes, or Dutch agronomic regions. |
| `hard-to-come-by input` | [`management.py`](/Users/mfr/code/soilytix/Open-Bodem-Index-Calculator/py/R/management.py#L1), [`pesticides.py`](/Users/mfr/code/soilytix/Open-Bodem-Index-Calculator/py/R/pesticides.py#L1), [`nematode.py`](/Users/mfr/code/soilytix/Open-Bodem-Index-Calculator/py/R/nematode.py#L1) | Depend on management history or assays that are usually absent from routine soil samples. |
| `aggregate / lower priority` | [`obic.py`](/Users/mfr/code/soilytix/Open-Bodem-Index-Calculator/py/R/obic.py#L1), [`bodemconditiescore.py`](/Users/mfr/code/soilytix/Open-Bodem-Index-Calculator/py/R/bodemconditiescore.py#L1) | These orchestrate many other indicators rather than adding a small reusable formula. |

## Complexity Order

This order is from easiest to compute with routine sample inputs to the more table-driven or formula-heavy functions.

| Order | Function | Complexity | Sugar beet importance |
| --- | --- | --- | --- |
| 1 | `calc_cec` | very low | medium |
| 2 | `ind_cec` | very low | medium |
| 3 | `evaluate_logistic` | very low | medium |
| 4 | `evaluate_parabolic` | very low | low |
| 5 | `cf_ind_importance` | very low | low |
| 6 | `calc_root_depth` | very low | medium |
| 7 | `ind_resistance` | very low | medium |
| 8 | `calc_bulk_density` | low | high |
| 9 | `calc_organic_carbon` | low | high |
| 10 | `calc_crumbleability` | low | high |
| 11 | `calc_sealing_risk` | low | high |
| 12 | `calc_winderodibility` | low | low |
| 13 | `calc_phosphate_availability` | low | high |
| 14 | `ind_phosphate_availability` | low | high |
| 15 | `calc_cropclass` | low | medium |
| 16 | `calc_makkink` | low | medium |
| 17 | `calc_rotation_fraction` | medium | medium |
| 18 | `calc_grass_age` | medium | low |
| 19 | `calc_aggregate_stability` | medium | medium |
| 20 | `calc_pmn` | medium | medium |
| 21 | `calc_nlv` | medium | high |
| 22 | `calc_ph_delta` | medium | high |
| 23 | `calc_psp` | medium | medium |
| 24 | `calc_potassium_availability` | high | medium |
| 25 | `calc_magnesium_availability` | high | medium |
| 26 | `calc_workability` | high | high |
| 27 | `pf_curve` | high | medium |
| 28 | `ptf_wosten_2001` | high | medium |
| 29 | `calc_waterretention` | high | high |
| 30 | `calc_permeability` | high | high |

## Sugar Beet Example

Sugar beet is BRP crop code `256` in [`data/crops.obic.csv`](/Users/mfr/code/soilytix/Open-Bodem-Index-Calculator/data/crops.obic.csv#L1). In the cached crop lookup it maps to:

- crop category: `akkerbouw`
- phosphate group: `arable`
- season key: `suikerbieten`
- Makkink class: `bol en knolgewassen`

Example routine sample:

| Variable | Value |
| --- | --- |
| `crop_code` | `256` |
| `soil_code` | `AgriculturalSoilTypeCode.RIVER_CLAY` |
| organic matter | `3.6 %` |
| clay | `18 %` |
| silt | `27 %` |
| sand | `55 %` |
| pH (CaCl2) | `6.8` |
| P-water | `28 mg P2O5/L` |

Example code:

```python
from R.bulk_density import calc_bulk_density
from R.crumbleability import calc_crumbleability, ind_crumbleability
from R.groundwater_recharge import calc_permeability, ind_permeability
from R.ph import calc_ph_delta, ind_ph
from R.phosphate_availability import calc_phosphate_availability, ind_phosphate_availability
from R.types import AgriculturalSoilTypeCode

crop_code = 256

bulk_density = calc_bulk_density(organic_matter_pct=3.6, clay_pct=18.0)
crumbleability = calc_crumbleability(organic_matter_pct=3.6, clay_pct=18.0, ph_cacl2=6.8)
crumbleability_score = ind_crumbleability(crumbleability, crop_code)
phosphate_index = calc_phosphate_availability(crop_code, p_water_mg_p2o5_per_l=28.0)
phosphate_score = ind_phosphate_availability(phosphate_index)
ph_delta = calc_ph_delta(crop_code, AgriculturalSoilTypeCode.RIVER_CLAY, 3.6, 18.0, 6.8, 0.0, 0.2, 0.25, 0.0, 0.0, 0.55)
ph_score = ind_ph(ph_delta)
permeability = calc_permeability(clay_pct=18.0, sand_pct=55.0, silt_pct=27.0, organic_matter_pct=3.6)
permeability_score = ind_permeability(permeability)
```

Current outputs:

| Factor | Output | Interpretation for sugar beet |
| --- | --- | --- |
| bulk density | `1210.44 kg/m3` | acceptable topsoil density |
| crumbleability | `8.09` | structurally favorable seedbed |
| crumbleability indicator | `1.00` | strong |
| phosphate index | `2.80` | good P availability |
| phosphate indicator | `0.684` | moderate to good |
| pH delta | `0.00` | no pH penalty in this crop plan |
| pH indicator | `0.999` | essentially optimal |
| permeability | `58.52 cm/day` | acceptable drainage / infiltration |
| permeability indicator | `0.359` | serviceable, not especially strong |

For sugar beet, the most important currently implemented factors are usually structure (`crumbleability`, `sealing`, `workability`), water (`waterretention`, `permeability`, `precipitation surplus`), and nutrient supply (`phosphate`, `pH`, `nitrogen`).

## Shared Input Types

The canonical argument descriptions are in [`py/R/types.py`](/Users/mfr/code/soilytix/Open-Bodem-Index-Calculator/py/R/types.py#L1). These are the main aliases used by the implemented functions.

| Alias | Meaning | Expected form | Typical asserted range | Unit |
| --- | --- | --- | --- | --- |
| `BrpCropCode` | Dutch BRP crop or land-use code | integer code | must exist in `crops.obic.csv` | none |
| `AgriculturalSoilTypeCode` | OBIC agricultural soil type code | enum member such as `AgriculturalSoilTypeCode.SEA_CLAY` | fixed enum from `soils.obic.csv` | none |
| `NutrientSoilGroupCode` | nutrient soil group | enum member such as `NutrientSoilGroupCode.SAND` | fixed enum from `soils.obic.csv` | none |
| `WorkabilitySoilGroupCode` | workability soil group | enum member such as `WorkabilitySoilGroupCode.LOESS` | fixed enum from `soils.obic.csv` | none |
| `CropNitrogenGroupCode` | crop N grouping from `crops.obic` | enum member such as `CropNitrogenGroupCode.ARABLE` | fixed enum from `crops.obic.csv` | none |
| `CropCategoryCode` | crop category from `crops.obic` | enum member such as `CropCategoryCode.GRASSLAND` | fixed enum from `crops.obic.csv` | none |
| `CropWaterStressCode` | crop water-stress grouping from `crops.obic` | enum member such as `CropWaterStressCode.SUGAR_BEET` | fixed enum from `crops.obic.csv` | none |
| `CropPhosphorusCode` | crop phosphorus grouping from `crops.obic` | enum member such as `CropPhosphorusCode.ARABLE` | fixed enum from `crops.obic.csv` | none |
| `SeasonYieldLossCode` | season yield-loss grouping from `season.obic` | enum member such as `SeasonYieldLossCode.SOWN_VEGETABLES` | fixed enum from `season.obic.csv` | none |
| `NutrientCode` | nutrient selector for crop classes | enum member such as `NutrientCode.PHOSPHORUS` | fixed enum | none |
| `RotationCropGroup` | crop group used in rotation summaries | enum member such as `RotationCropGroup.GRASS` | fixed enum | none |
| `WaterRetentionKind` | requested water-retention output | enum member such as `WaterRetentionKind.PLANT_AVAILABLE_WATER` | fixed enum | none |
| `OrganicMatterPct` | loss-on-ignition organic matter | float | usually `0..100` | `%` |
| `ClayPct` | clay fraction | float | `0..100` | `%` |
| `SiltPct` | silt fraction | float | `0..100` | `%` |
| `SandPct` | sand fraction | float | `0..100` | `%` |
| `PhCaCl2` | soil pH in CaCl2 | float | usually `2..10` or `0..14` | pH |
| `BulkDensityKgPerM3` | bulk density | float | usually `100..1900` | `kg/m3` |
| `CationExchangeCapacityMmolcPerKg` | measured CEC | float | usually `0..1000` | `mmol(+)/kg` |
| `PWaterMgP2O5PerL` | water-extractable P | float | usually `1..250` | `mg P2O5/L` |
| `PAlMgP2O5Per100G` | P-AL soil test | float | usually `1..250` | `mg P2O5/100 g` |
| `PCaCl2MgPPerL` | CaCl2-extractable P | float | usually `0.1..100` | `mg P/L` |
| `PotassiumCaCl2MgPerKg` | CaCl2-extractable K | float | usually `0..800` | `mg K/kg` |
| `MagnesiumCaCl2MgPerKg` | CaCl2-extractable Mg | float | usually `1..1100` | `mg Mg/kg` |
| `PotassiumOccupancyPct` | K share of the exchange complex | float | usually `0.1..50` | `% of CEC` |
| `OrganicNitrogenMgPerKg` | total organic N | float | usually `0.1..30000` | `mg N/kg` |
| `PotentiallyMineralizableNitrogenMgPerKg` | PMN test value | float | usually `0..1000` | `mg N/kg` |
| `CarbonNitrogenRatio` | carbon:nitrogen ratio | float | usually `0.1..50` | `-` |
| `OrganicCarbonKgPerHa` | organic carbon stock | float | positive | `kg C/ha` |
| `GrassAgeYears` | grass sward age | float | usually `0..99` | `year` |
| `CropPlanFraction` | crop-plan share | float | `0..1` | fraction |
| `MonthNumber` | calendar month | integer | `1..12` | month |
| `GroundwaterDepthCm` | GHG or GLG depth | float | `>= 0` | `cm below surface` |
| `WorkingDepthCm` | critical working depth | float | usually `0..400` | `cm` |
| `CompostFrequencyYears` | average compost interval | float | usually `0..100` | `year` |

## Usage

Use the mirrored modules from the repository root:

```bash
PYTHONPATH=py python -c "from R.phosphate_availability import calc_phosphate_availability; print(calc_phosphate_availability(256, p_water_mg_p2o5_per_l=28.0))"
```

Run the GeoJSON helper from the repository root:

```bash
PYTHONPATH=py python -m R.helpers path/to/fields.geojson
```

The helper uses [`py/geojson_property_aliases.json`](/Users/mfr/code/soilytix/Open-Bodem-Index-Calculator/py/geojson_property_aliases.json#L1) with the format `measurement_column -> [possible matches]`. Each match can be either a plain string alias or an object with `match`, `conversion`, `source_unit`, and `note` for simple unit conversions such as `mg/kg -> ug/kg` or `% -> mg/kg`. The allowed input variables are the `measurement` rows from [`data/column_description.obic.csv`](/Users/mfr/code/soilytix/Open-Bodem-Index-Calculator/data/column_description.obic.csv#L1), plus the technical `ID` field. On each pass it writes:

| Output | Meaning |
| --- | --- |
| `*.property-matches.json` | all property names that were matched to canonical calculator variables |
| `*.unmatched-properties.json` | properties still unmatched, with suggested OBIC measurement columns including English descriptions and units |
| `*.obi.geojson` | computed scalar outputs per feature, unless `--append-props` is used |
| `*.obi.recommendations.geojson` | grouped and BKP recommendation output per feature |

If unmatched properties remain, the helper waits for manual edits to the alias config and retries until you press Enter again, type `done`, or type `quit`. During that prompt it prints the top suggested OBIC measurement columns together with their English descriptions and units.
