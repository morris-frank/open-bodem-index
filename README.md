<img src="https://raw.githubusercontent.com/morris-frank/open-bodem-index/main/icons/icon.png" align="left" width="128" hspace="16" alt="open-bodem-index icon">

<h3>open-bodem-index</h3>

<p>
  <sub>SOIL HEALTH SCORES FROM PYTHON</sub>
  <br>
  <strong>A dependency-free Python port of the Open Bodem Index, the Dutch soil health assessment framework.</strong>
  <br>
  <br>
  <a href="https://github.com/morris-frank/open-bodem-index/actions/workflows/ci.yml">
    <img src="https://img.shields.io/github/actions/workflow/status/morris-frank/open-bodem-index/ci.yml?style=flat-square&amp;label=CI&amp;labelColor=16211B&amp;color=1AB172" alt="CI">
  </a>
  <a href="https://pypi.org/project/open-bodem-index/">
    <img src="https://img.shields.io/pypi/v/open-bodem-index?style=flat-square&amp;label=PyPI&amp;labelColor=16211B&amp;color=1AB172" alt="PyPI version">
  </a>
  <img src="https://img.shields.io/badge/upstream-OBIC%204.4.2-8EDE3D?style=flat-square&amp;labelColor=16211B" alt="Synced with upstream OBIC 4.4.2">
  <a href="pyproject.toml">
    <img src="https://img.shields.io/badge/python-3.12%2B-1AB172?style=flat-square&amp;labelColor=16211B" alt="Python 3.12 or newer">
  </a>
  <img src="https://img.shields.io/badge/dependencies-none-8EDE3D?style=flat-square&amp;labelColor=16211B" alt="No runtime dependencies">
</p>

<br clear="left">

- [What it does](#what-it-does)
- [Install](#install)
- [Usage](#usage)
- [Upstream](#upstream)
- [Development](#development)

## What it does

Ports the indicator functions of [nmi-agro/Open-Bodem-Index-Calculator](https://github.com/nmi-agro/Open-Bodem-Index-Calculator)
(R) to plain Python, one scalar call per field, with the upstream reference tables bundled.

- **Scalar indicators and helpers**: phosphate, potassium, pH, nitrogen, crumbleability,
  workability, water retention, compaction and the rest, each a `calc_*` / `ind_*` pair as upstream.
- **Typed inputs**: crop, soil and rotation codes are enums; units sit in the parameter names.
- **Bundled data**: the OBIC CSV/JSON tables live in `src/open_bodem_index/data`.
- **GeoJSON helper**: fuzzy-matches field properties to OBIC inputs and computes every derived
  variable the available inputs allow.

It does not port the aggregate workflows (`obic_field`, `obic_field_dt`, `obic_farm`), or modules
that need location-specific Dutch datasets or management history (groundwater recharge,
management); those raise `NotImplementedError`.

## Install

```bash
pip install open-bodem-index   # or: uv add open-bodem-index
```

Published on [PyPI](https://pypi.org/project/open-bodem-index/). Versions follow the upstream OBIC release
the port is synced with: `4.4.2` here is OBIC `4.4.2`. Release history:
[PyPI](https://pypi.org/project/open-bodem-index/#history),
[GitHub deployments](https://github.com/morris-frank/open-bodem-index/deployments/pypi).

## Usage

```python
from open_bodem_index.phosphate_availability import calc_phosphate_availability

calc_phosphate_availability(256, p_water_mg_p2o5_per_l=28.0)
```

```bash
open-bodem-index-geojson path/to/fields.geojson
```

## Upstream

Synced with OBIC 4.4.2 (2026-11-03, commit `af1cf11`); the package version matches the upstream release. Method and original documentation:
[nmi-agro.github.io/Open-Bodem-Index-Calculator](https://nmi-agro.github.io/Open-Bodem-Index-Calculator/index.html),
and `docs/obic_calculation_flow.md` for the indicator graph.

> Ros G, Verweij S, Janssen S, de Haan J, Fujita Y (2022). "An Open Soil Health Assessment
> Framework Facilitating Sustainable Soil Management." Environmental Science & Technology.
> doi:10.1021/acs.est.2c04516.

## Development

Needs mise. Everything else comes from `mise.toml`.

```bash
git clone https://github.com/morris-frank/open-bodem-index && cd open-bodem-index
mise install      # tools, frozen uv sync, git hooks
mise run check    # ruff, tests, gitleaks, osv-scanner: everything CI runs
```

To release after an upstream sync, set the upstream version in `pyproject.toml` and
`src/open_bodem_index/__init__.py`, run `uv lock`, then push a matching tag (`git tag v4.4.2 && git push origin v4.4.2`).
The [Release workflow](.github/workflows/release.yml) runs the checks, builds and publishes to PyPI by trusted publishing.

`AGENTS.md` is the working agreement.
