# Python Soil Functions

The Python translation now mirrors the R layout under [`py/R`](/Users/mfr/code/soilytix/Open-Bodem-Index-Calculator/py/R). Every R source file has a Python counterpart with the same stem name. Implemented modules contain working Python functions. Skipped modules raise `NotImplementedError` with a short reason in the file itself.

Shared argument types and shared helper functions live in [`py/R/shared.py`](/Users/mfr/code/soilytix/Open-Bodem-Index-Calculator/py/R/shared.py#L1). The argument aliases there use `Annotated[...]` so one place now holds the descriptions for the common variables.

## Implemented Files

| Python file | Main functions now available | Why it was included |
| --- | --- | --- |
| [`evaluate.py`](/Users/mfr/code/soilytix/Open-Bodem-Index-Calculator/py/R/evaluate.py#L1) | `evaluate_logistic`, `evaluate_parabolic`, `cf_ind_importance` | Reused by many indicators. |
| [`cec.py`](/Users/mfr/code/soilytix/Open-Bodem-Index-Calculator/py/R/cec.py#L1) | `calc_cec`, `calc_aggregate_stability`, `ind_cec`, `ind_aggregate_stability` | Generic soil chemistry, low input burden. |
| [`bulk_density.py`](/Users/mfr/code/soilytix/Open-Bodem-Index-Calculator/py/R/bulk_density.py#L1) | `calc_bulk_density` | Very common physical soil property. |
| [`organic_carbon.py`](/Users/mfr/code/soilytix/Open-Bodem-Index-Calculator/py/R/organic_carbon.py#L1) | `calc_organic_carbon` | Directly useful from OM, density, and rooting depth. |
| [`crumbleability.py`](/Users/mfr/code/soilytix/Open-Bodem-Index-Calculator/py/R/crumbleability.py#L1) | `calc_crumbleability` | Important for seedbed quality and harvestability. |
| [`sealing.py`](/Users/mfr/code/soilytix/Open-Bodem-Index-Calculator/py/R/sealing.py#L1) | `calc_sealing_risk` | Important for emergence after rainfall. |
| [`resistance.py`](/Users/mfr/code/soilytix/Open-Bodem-Index-Calculator/py/R/resistance.py#L1) | `ind_resistance` | Simple OM-based resilience score. |
| [`phosphate_availability.py`](/Users/mfr/code/soilytix/Open-Bodem-Index-Calculator/py/R/phosphate_availability.py#L1) | `calc_phosphate_availability`, `ind_phosphate_availability` | Sugar beet uses the `arable` branch directly. |
| [`waterretention.py`](/Users/mfr/code/soilytix/Open-Bodem-Index-Calculator/py/R/waterretention.py#L1) | `calc_waterretention`, `ind_waterretention`, `pf_curve`, `ptf_wosten_2001` | Strong sugar beet relevance from only texture and OM. |
| [`groundwater_recharge.py`](/Users/mfr/code/soilytix/Open-Bodem-Index-Calculator/py/R/groundwater_recharge.py#L1) | `calc_permeability`, `ind_permeability` | Topsoil water movement is important and low-input enough. |

## Stubbed Files

All other mirrored files currently raise a short `NotImplementedError`. The reason is always one of these:

- `location-specific`: Dutch crop codes, groundwater classes, or Dutch lookup tables.
- `hard-to-come-by input`: management history, PMN, nematode assays, or detailed crop-history data.
- `lower sugar beet priority`: not the strongest first-pass target for sugar beet decision support.

Representative examples:

- [`py/R/nitrogen_efficiency.py`](/Users/mfr/code/soilytix/Open-Bodem-Index-Calculator/py/R/nitrogen_efficiency.py#L1): skipped because it depends on Dutch groundwater classes.
- [`py/R/management.py`](/Users/mfr/code/soilytix/Open-Bodem-Index-Calculator/py/R/management.py#L1): skipped because management inputs are hard to come by.
- [`py/R/metals.py`](/Users/mfr/code/soilytix/Open-Bodem-Index-Calculator/py/R/metals.py#L1): skipped because it is lower priority for sugar beet in this first pass.

## Complexity Order

| Order | Function | File | Complexity | Sugar beet importance |
| --- | --- | --- | --- | --- |
| 1 | `evaluate_logistic` | [`evaluate.py`](/Users/mfr/code/soilytix/Open-Bodem-Index-Calculator/py/R/evaluate.py#L1) | Very low | Medium |
| 2 | `evaluate_parabolic` | [`evaluate.py`](/Users/mfr/code/soilytix/Open-Bodem-Index-Calculator/py/R/evaluate.py#L1) | Very low | Low |
| 3 | `cf_ind_importance` | [`evaluate.py`](/Users/mfr/code/soilytix/Open-Bodem-Index-Calculator/py/R/evaluate.py#L1) | Very low | Low |
| 4 | `calc_cec` | [`cec.py`](/Users/mfr/code/soilytix/Open-Bodem-Index-Calculator/py/R/cec.py#L1) | Very low | Medium |
| 5 | `ind_cec` | [`cec.py`](/Users/mfr/code/soilytix/Open-Bodem-Index-Calculator/py/R/cec.py#L1) | Very low | Medium |
| 6 | `ind_resistance` | [`resistance.py`](/Users/mfr/code/soilytix/Open-Bodem-Index-Calculator/py/R/resistance.py#L1) | Very low | Medium |
| 7 | `calc_organic_carbon` | [`organic_carbon.py`](/Users/mfr/code/soilytix/Open-Bodem-Index-Calculator/py/R/organic_carbon.py#L1) | Low | High |
| 8 | `calc_bulk_density` | [`bulk_density.py`](/Users/mfr/code/soilytix/Open-Bodem-Index-Calculator/py/R/bulk_density.py#L1) | Low | High |
| 9 | `calc_sealing_risk` | [`sealing.py`](/Users/mfr/code/soilytix/Open-Bodem-Index-Calculator/py/R/sealing.py#L1) | Low | High |
| 10 | `calc_crumbleability` | [`crumbleability.py`](/Users/mfr/code/soilytix/Open-Bodem-Index-Calculator/py/R/crumbleability.py#L1) | Low | High |
| 11 | `calc_phosphate_availability` | [`phosphate_availability.py`](/Users/mfr/code/soilytix/Open-Bodem-Index-Calculator/py/R/phosphate_availability.py#L1) | Low | High |
| 12 | `ind_phosphate_availability` | [`phosphate_availability.py`](/Users/mfr/code/soilytix/Open-Bodem-Index-Calculator/py/R/phosphate_availability.py#L1) | Low | High |
| 13 | `calc_aggregate_stability` | [`cec.py`](/Users/mfr/code/soilytix/Open-Bodem-Index-Calculator/py/R/cec.py#L1) | Medium | Medium |
| 14 | `ind_aggregate_stability` | [`cec.py`](/Users/mfr/code/soilytix/Open-Bodem-Index-Calculator/py/R/cec.py#L1) | Medium | Medium |
| 15 | `pf_curve` | [`waterretention.py`](/Users/mfr/code/soilytix/Open-Bodem-Index-Calculator/py/R/waterretention.py#L1) | Medium | Medium |
| 16 | `calc_waterretention` | [`waterretention.py`](/Users/mfr/code/soilytix/Open-Bodem-Index-Calculator/py/R/waterretention.py#L1) | Medium | High |
| 17 | `ind_waterretention` | [`waterretention.py`](/Users/mfr/code/soilytix/Open-Bodem-Index-Calculator/py/R/waterretention.py#L1) | Medium | High |
| 18 | `ptf_wosten_2001` | [`waterretention.py`](/Users/mfr/code/soilytix/Open-Bodem-Index-Calculator/py/R/waterretention.py#L1) | High | Medium |
| 19 | `calc_permeability` | [`groundwater_recharge.py`](/Users/mfr/code/soilytix/Open-Bodem-Index-Calculator/py/R/groundwater_recharge.py#L1) | High | High |
| 20 | `ind_permeability` | [`groundwater_recharge.py`](/Users/mfr/code/soilytix/Open-Bodem-Index-Calculator/py/R/groundwater_recharge.py#L1) | High | High |

## Sugar Beet Example

Sugar beet is mapped to the OBIC `arable` phosphorus branch in [`data/crops.obic.csv`](/Users/mfr/code/soilytix/Open-Bodem-Index-Calculator/data/crops.obic.csv#L23).

Example sample:

- organic matter: `3.6 %`
- clay: `18 %`
- silt: `27 %`
- sand: `55 %`
- pH (CaCl2): `6.8`
- P-water: `28 mg P2O5/L`

Example code:

```python
from R.bulk_density import calc_bulk_density
from R.crumbleability import calc_crumbleability
from R.groundwater_recharge import calc_permeability, ind_permeability
from R.phosphate_availability import calc_phosphate_availability, ind_phosphate_availability

bulk_density = calc_bulk_density(organic_matter_pct=3.6, clay_pct=18.0)
crumbleability = calc_crumbleability(organic_matter_pct=3.6, clay_pct=18.0, ph_cacl2=6.8)
phosphate_index = calc_phosphate_availability(crop_group="arable", p_water_mg_p2o5_per_l=28.0)
phosphate_score = ind_phosphate_availability(phosphate_index)
permeability = calc_permeability(clay_pct=18.0, sand_pct=55.0, silt_pct=27.0, organic_matter_pct=3.6)
permeability_score = ind_permeability(permeability)
```

Outputs from the current Python implementation:

- `bulk_density = 1210.44 kg/m3`
- `crumbleability = 8.09`
- `phosphate_index = 2.80`
- `phosphate_score = 0.684`
- `permeability = 58.52 cm/day`
- `permeability_score = 0.359`

For sugar beet, this sample looks fairly good on phosphorus supply and structure. Permeability is acceptable but not especially strong.

## Shared Variable Types

The canonical variable descriptions are in [`shared.py`](/Users/mfr/code/soilytix/Open-Bodem-Index-Calculator/py/R/shared.py#L1). The main aliases used by the implemented functions are:

| Alias in `shared.py` | Meaning | Range asserted in code | Unit |
| --- | --- | --- | --- |
| `OrganicMatterPct` | Loss-on-ignition organic matter percentage | usually `0..100`, sometimes `> 0` where logs are used | `%` |
| `ClayPct` | Clay fraction of the sample | `0..100` | `%` |
| `SandPct` | Sand fraction of the sample | `0..100` | `%` |
| `SiltPct` | Silt fraction of the sample | `0..100` | `%` |
| `BulkDensityKgPerM3` | Measured or estimated bulk density | `100..1900` when asserted | `kg/m3` |
| `RootDepthM` | Crop rooting depth | `0..2` | `m` |
| `PhCaCl2` | Soil pH in CaCl2 | `0..14` | `pH` |
| `CationExchangeCapacityMmolcPerKg` | CEC lab value | `0..1000` | `mmol(+)/kg` |
| `PotassiumOccupancyPct` | K share of the exchange complex | `0..50` | `% of CEC` |
| `CalciumOccupancyPct` | Ca share of the exchange complex | `0..400` | `% of CEC` |
| `MagnesiumOccupancyPct` | Mg share of the exchange complex | `0..50` | `% of CEC` |
| `PermeabilityCmPerDay` | Topsoil permeability | `>= 0` | `cm/day` |
| `PWaterMgP2O5PerL` | Water-extractable phosphorus | `1..250` when used | `mg P2O5/L` |
| `PAlMgP2O5Per100G` | P-AL value | `1..250` when used | `mg P2O5 / 100 g` |
| `PCaCl2MgPPerL` | CaCl2-extractable phosphorus | `0.1..100` when used | `mg P/L` |
| `CropGroup` | Generic crop group | one of `arable`, `grass`, `maize`, `nature` | none |

## Usage

Use the mirrored modules with `PYTHONPATH=py python ...` from the repository root. Example:

```bash
PYTHONPATH=py python -c "from R.bulk_density import calc_bulk_density; print(calc_bulk_density(3.6, clay_pct=18.0))"
```
