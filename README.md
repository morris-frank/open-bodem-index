# Open Bodem Index Python Package

Python implementation of https://github.com/nmi-agro/Open-Bodem-Index-Calculator

> Ros G, Verweij S, Janssen S, de Haan J, Fujita Y (2022). “An Open Soil Health Assessment Framework Facilitating Sustainable Soil Management.” Environmental Science & Technology. doi:10.1021/acs.est.2c04516.

Original documentation: https://nmi-agro.github.io/Open-Bodem-Index-Calculator/index.html

Synced with upstream OBIC 4.4.2 (2026-11-03, commit `af1cf11`).

---

Install locally:

```bash
pip install -e .
```

Example:

```python
from open_bodem_index.phosphate_availability import calc_phosphate_availability

value = calc_phosphate_availability(256, p_water_mg_p2o5_per_l=28.0)
print(value)
```

### GeoJSON helper

```bash
open-bodem-index-geojson path/to/fields.geojson
```

Loads the locations from a geoJSON file, and automatically tries to to fuzzy-match existing attributes and computes all derived variables, given the available inputs.

---

What is included:

- Scalar indicator and helper modules mirrored from the existing Open Bodem Index Python port.
- Bundled CSV and JSON reference data in `src/open_bodem_index/data`.
- Regression coverage in `tests/test_soil.py`.

What is still intentionally incomplete:

- Aggregate workflows such as `obic_field`, `obic_field_dt`, and `obic_farm`.
- Modules that still depend on location-specific Dutch datasets or management-history inputs.