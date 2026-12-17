# open-bodem-index

Python port of the R package nmi-agro/Open-Bodem-Index-Calculator (OBIC).

## Rules

1. **Upstream is the spec.** Every formula, coefficient and table mirrors OBIC; a deviation is a
   bug unless a comment at the line says why. Record the synced version and commit in `README.md`.
2. **No runtime dependencies.** Standard library only, so the package drops into any environment.
3. **Asserts are the input contract**, mirroring upstream's `checkmate` guards.
4. **Unported functions raise** via `raise_not_implemented` with the reason, never a guess.
5. **Data tables are upstream's**, regenerated from the `.rda` files (`data/conert_rda.py`), never
   hand-edited.

## Syncing upstream

Diff `R/`, `data/` and `NEWS.md` from the last synced commit to upstream HEAD; port what touches
implemented functions, update the expected values in `tests/test_soil.py` from upstream's
`tests/testthat`, and note what was skipped in the commit message.

## Layout

- `src/open_bodem_index/`: one module per upstream `R/*.R` file; `types.py` and `data.py` hold the
  enums and table records.
- `tests/test_soil.py`: regression values taken from upstream's tests.

## Done

`mise run check` is green; new logic has a test with upstream's expected values.
