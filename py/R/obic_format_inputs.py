from __future__ import annotations

from .shared import raise_not_implemented


def format_soilcompaction(*_: object, **__: object) -> str:
    raise_not_implemented("Skipped for now: depends on Dutch compaction classes.")


def format_aer(*_: object, **__: object) -> str:
    raise_not_implemented("Skipped for now: depends on location-specific coding.")
