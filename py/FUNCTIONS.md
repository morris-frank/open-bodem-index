# Python Soil Functions

This folder contains the first Python translation batch for the OBIC R repository. I selected the functions that are easiest to compute from a normal chemo-physical soil sample, need little extra context, and do not depend on Dutch lookup tables or BRP crop codes.

For sugar beet, the most important functions in this first batch are the ones that describe structure, trafficability, phosphorus supply, and water movement:

- `calc_phosphate_availability` and `ind_phosphate_availability`: sugar beet falls in the original OBIC `arable` phosphorus branch, so these are directly useful.
- `calc_crumbleability`: sugar beet establishment and harvestability depend strongly on a workable crumb structure.
- `calc_sealing_risk`: sensitive seedlings suffer when the topsoil seals after rain.
- `calc_bulk_density`, `calc_organic_carbon`, and `calc_permeability`: these help interpret rooting room, topsoil mass, and infiltration.
- `calc_aggregate_stability`: helpful when you also have CEC occupation data from a fuller lab package.

## Complexity Order

| Order | Python function | R source | Complexity | Sugar beet importance | Why it matters |
| --- | --- | --- | --- | --- | --- |
| 1 | `evaluate_logistic` | `evaluate_logistic` | Very low | Medium | Shared scoring curve used by several indicators. |
| 2 | `evaluate_parabolic` | `evaluate_parabolic` | Very low | Low | Useful generic evaluator, not sugar-beet-specific by itself. |
| 3 | `cf_ind_importance` | `cf_ind_importance` | Very low | Low | Weighting helper for combining scores. |
| 4 | `calc_cec` | `calc_cec` | Very low | Medium | Keeps measured CEC in a clean Python form. |
| 5 | `ind_cec` | `ind_cec` | Very low | Medium | Scores cation buffering capacity. |
| 6 | `ind_resistance` | `ind_resistance` | Very low | Medium | Organic matter proxy for biological resilience. |
| 7 | `calc_organic_carbon` | `calc_organic_carbon` | Low | High | Converts OM, density, and rooting depth into stock per hectare. |
| 8 | `calc_bulk_density` | `calc_bulk_density` | Low | High | Bulk density controls rooting room and trafficability. |
| 9 | `calc_sealing_risk` | `calc_sealing_risk` | Low | High | Important for emergence and surface runoff risk. |
| 10 | `calc_crumbleability` | `calc_crumbleability` | Low | High | Strongly linked to seedbed quality and harvest conditions. |
| 11 | `calc_phosphate_availability` | `calc_phosphate_availability` | Low | High | Sugar beet uses the `arable` branch from the original crop table. |
| 12 | `ind_phosphate_availability` | `ind_phosphate_availability` | Low | High | Turns phosphorus status into a 0-1 score. |
| 13 | `calc_aggregate_stability` | `calc_aggregatestability` | Medium | Medium | Needs base-cation occupation data, but useful for structure interpretation. |
| 14 | `ind_aggregate_stability` | `ind_aggregatestability` | Medium | Medium | Scores the aggregate stability distance. |
| 15 | `pf_curve` | `pF_curve` | Medium | Medium | Core hydraulic helper for soil water retention calculations. |
| 16 | `ptf_wosten_2001` | `pFpara_ptf_Wosten2001` | High | Medium | Pedotransfer function from texture and OM to hydraulic parameters. |
| 17 | `calc_permeability` | `calc_permeability` | High | High | Describes infiltration and downward water movement. |
| 18 | `ind_permeability` | `ind_permeability` | High | High | Scores whether permeability is favorable. |

## Sugar Beet Example

Sugar beet is mapped to the OBIC `arable` phosphate branch in [`data/crops.obic.csv`](/Users/mfr/code/soilytix/Open-Bodem-Index-Calculator/data/crops.obic.csv).

Example sample:

- organic matter: `3.6 %`
- clay: `18 %`
- silt: `27 %`
- sand: `55 %`
- pH (CaCl2): `6.8`
- P-water: `28 mg P2O5/L`

Example code:

```python
from obic_py import (
    calc_bulk_density,
    calc_crumbleability,
    calc_permeability,
    calc_phosphate_availability,
    ind_permeability,
    ind_phosphate_availability,
)

bulk_density = calc_bulk_density(organic_matter_pct=3.6, clay_pct=18.0)
crumbleability = calc_crumbleability(organic_matter_pct=3.6, clay_pct=18.0, ph_cacl2=6.8)
phosphate_index = calc_phosphate_availability(crop_group="arable", p_water_mg_p2o5_per_l=28.0)
phosphate_score = ind_phosphate_availability(phosphate_index)
permeability = calc_permeability(clay_pct=18.0, sand_pct=55.0, silt_pct=27.0, organic_matter_pct=3.6)
permeability_score = ind_permeability(permeability)
```

Interpretation:

- `bulk_density = 1210.44 kg/m3`
- `crumbleability = 8.09`
- `phosphate_index = 2.80`
- `phosphate_score = 0.684`
- `permeability = 58.52 cm/day`
- `permeability_score = 0.359`

These numbers mean the example soil looks favorable for sugar beet phosphorus supply and seedbed structure, while permeability is acceptable but not especially strong.

## Parameter Reference

| Parameter | Type | Range asserted in Python | Unit | Used by | Notes |
| --- | --- | --- | --- | --- | --- |
| `value` | `float` | context dependent | varies | `evaluate_logistic`, `evaluate_parabolic` | Generic helper input. |
| `growth_rate` | `float` | any finite value, `shape > 0` | none | `evaluate_logistic` | Logistic steepness. |
| `midpoint` | `float` | any finite value | none | `evaluate_logistic` | Logistic center. |
| `shape` | `float` | `> 0` | none | `evaluate_logistic` | Logistic asymmetry parameter. |
| `plateau_start` | `float` | `> 0` | same as `value` | `evaluate_parabolic` | Point where the parabola reaches 1. |
| `score` | `float` | `>= 0` | none | `cf_ind_importance` | Lower scores get stronger weight. |
| `cation_exchange_capacity_mmolc_per_kg` | `float` | `0..1000` | `mmol(+)/kg` | `calc_cec` | Direct lab measurement. |
| `cec_index` | `float` | `0..1000` | `mmol(+)/kg` | `ind_cec` | Usually the output of `calc_cec`. |
| `is_sandy_soil` | `bool` | `True` or `False` | none | `calc_aggregate_stability` | Generic replacement for Dutch soil labels. |
| `organic_matter_pct` | `float` | usually `0..100`, sometimes `> 0` where logs/divisions are used | `%` | many functions | Loss-on-ignition organic matter percentage. |
| `potassium_occupancy_pct` | `float` | `0..50` | `% of CEC` | `calc_aggregate_stability` | Requires fuller cation analysis. |
| `calcium_occupancy_pct` | `float` | `0..400` | `% of CEC` | `calc_aggregate_stability` | Uses the same limits as the R code. |
| `magnesium_occupancy_pct` | `float` | `0..50` | `% of CEC` | `calc_aggregate_stability` | Uses the same limits as the R code. |
| `aggregate_stability_distance` | `float` | `0..1` | index | `ind_aggregate_stability` | Output of `calc_aggregate_stability`. |
| `clay_pct` | `float` | `0..100` | `%` | several functions | Clay fraction of the sample. |
| `is_clay_like_soil` | `bool` | `True` or `False` | none | `calc_bulk_density` | Fallback only when `clay_pct` is unavailable. |
| `bulk_density_kg_per_m3` | `float` | `100..1900` | `kg/m3` | `calc_organic_carbon` | Measured or estimated bulk density. |
| `root_depth_m` | `float` | `0..2` | `m` | `calc_organic_carbon` | Crop rooting depth used for stock calculation. |
| `ph_cacl2` | `float` | `0..14` | `pH` | `calc_crumbleability` | pH in CaCl2. |
| `pressure_head_cm` | `float` | any finite value | `cm water column` | `pf_curve` | Usually negative suction head in use. |
| `theta_r` | `float` | `0..1` | `cm3/cm3` | `pf_curve` | Residual water content. |
| `theta_s` | `float` | `0..1` and `>= theta_r` | `cm3/cm3` | `pf_curve` | Saturated water content. |
| `alpha_per_cm` | `float` | `> 0` | `1/cm` | `pf_curve` | Van Genuchten alpha. |
| `n_shape` | `float` | `> 1` | none | `pf_curve` | Van Genuchten n. |
| `loam_pct` | `float` | `> 0..100` | `%` | `ptf_wosten_2001` | In the original R code this is clay + silt in the mineral fraction. |
| `sand_median_um` | `float` | `> 0..2000` | `um` | `ptf_wosten_2001` | Default `150` like the R code. |
| `is_topsoil` | `bool` | `True` or `False` | none | `ptf_wosten_2001` | Default `True` like the R topsoil branch. |
| `sand_pct` | `float` | `0..100` | `%` | `calc_permeability` | Sand fraction of the sample. |
| `silt_pct` | `float` | `0..100` | `%` | `calc_permeability` | Silt fraction of the sample. |
| `permeability_cm_per_day` | `float` | `>= 0` | `cm/day` | `ind_permeability` | Output of `calc_permeability`. |
| `crop_group` | `str` | `arable`, `grass`, `maize`, `nature` | none | `calc_phosphate_availability` | Generic replacement for Dutch BRP crop codes. Sugar beet uses `arable`. |
| `p_al_mg_p2o5_per_100g` | `float` | `1..250` when used | `mg P2O5 / 100 g` | `calc_phosphate_availability` | Used for grass and maize branches. |
| `p_cacl2_mg_p_per_l` | `float` | `0.1..100` when used | `mg P / L` | `calc_phosphate_availability` | Used for grass and maize branches. |
| `p_water_mg_p2o5_per_l` | `float` | `1..250` when used | `mg P2O5 / L` | `calc_phosphate_availability` | Used for arable crops such as sugar beet. |
| `phosphate_index` | `float` | `0..100` | index | `ind_phosphate_availability` | Output of `calc_phosphate_availability`. |

## Scope Notes

- I intentionally skipped the functions that depend on Dutch crop codes, Dutch soil type tables, weather tables, groundwater classes, or management defaults.
- `calc_bulk_density` and `calc_aggregate_stability` were slightly generalized so they can be used without Dutch soil labels.
- The code is scalar-first on purpose. It is easier to audit against the R formulas and easier to use inside pandas row-wise workflows.
- Use the package with `PYTHONPATH=py python` from the repository root, or add [`py`](/Users/mfr/code/soilytix/Open-Bodem-Index-Calculator/py) to your Python path.
