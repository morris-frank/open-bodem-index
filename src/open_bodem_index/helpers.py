from __future__ import annotations

import argparse
import importlib
import inspect
import json
import re
import unicodedata
from collections import Counter
from copy import deepcopy
from dataclasses import dataclass, field
from difflib import SequenceMatcher
from functools import cache
from math import isfinite
from pathlib import Path
from typing import Any

from .data import CropNameRecord, load_crop_names, load_measurement_column_descriptions
from .obic_recommendations import (
    adapt_field_scores_for_recommendations,
    obic_evalmeasure,
    obic_recommendations,
    obic_recommendations_bkp,
)
from .types import AgriculturalSoilTypeCode, BrpCropCode


def _conversion_alias(
    match: str,
    conversion: str,
    *,
    source_unit: str,
    note: str = "",
    factor: float | None = None,
) -> dict[str, object]:
    payload: dict[str, object] = {
        "match": match,
        "conversion": conversion,
        "source_unit": source_unit,
    }
    if note:
        payload["note"] = note
    if factor is not None:
        payload["factor"] = factor
    return payload


_EXTRA_PROPERTY_ALIASES: dict[str, list[object]] = {
    "ID": ["id", "field_id", "parcel_id", "feature_id"],
    "B_LU_BRP": ["crop_code", "brp_crop_code", "crop", "crop_name", "crop_name_en", "crop code"],
    "B_SOILTYPE_AGR": ["soil_code", "soil_type", "soil_type_name", "soiltype", "soil"],
    "A_CACO3_IF": [
        _conversion_alias(
            "chemistry__total inorganic carbon (%)",
            "percent_inorganic_carbon_to_percent_caco3",
            source_unit="%",
            note="Converts inorganic carbon percentage to CaCO3 equivalent percentage.",
        ),
    ],
    "A_CLAY_MI": ["clay_pct", "clay", "lutum", "physics__clay (%)"],
    "A_SAND_MI": ["sand_pct", "sand", "physics__sand (%)"],
    "A_SILT_MI": ["silt_pct", "silt", "loam", "physics__silt (%)"],
    "A_SOM_LOI": [
        "organic_matter_pct",
        "organic_matter",
        "organic_matter_content",
        "som",
        "om",
        "chemistry__soil organic matter (%)",
    ],
    "A_CN_FR": ["carbon_nitrogen_ratio", "cn_ratio", "chemistry__c/n ratio"],
    "A_PH_CC": ["ph_cacl2", "ph", "soil_ph", "chemistry__ph cacl2"],
    "A_CEC_CO": ["cation_exchange_capacity_mmolc_per_kg", "cec"],
    "A_K_CO_PO": ["potassium_occupancy_pct", "k_occupancy"],
    "A_K_CC": [
        "potassium_cacl2_mg_per_kg",
        "k_cacl2",
        _conversion_alias(
            "chemistry__potassium (mg/100g)",
            "mg_per_100g_to_mg_per_kg",
            source_unit="mg/100g",
            note="Converts mg/100g to mg/kg. Analytical method may still differ from the OBIC CaCl2 extraction column.",
        ),
    ],
    "A_CA_CO_PO": ["calcium_occupancy_pct", "ca_occupancy"],
    "A_MG_CO_PO": ["magnesium_occupancy_pct", "mg_occupancy"],
    "A_MN_CC": [
        "manganese_cacl2_ug_per_kg",
        "mn_cacl2",
        _conversion_alias(
            "chemistry__manganese (mg/kg)",
            "mg_per_kg_to_ug_per_kg",
            source_unit="mg/kg",
            note="Converts mg/kg to ug/kg. Analytical method may still differ from the OBIC CaCl2 extraction column.",
        ),
    ],
    "A_CU_CC": [
        "copper_cacl2_ug_per_kg",
        "cu_cacl2",
        _conversion_alias(
            "chemistry__copper (mg/kg)",
            "mg_per_kg_to_ug_per_kg",
            source_unit="mg/kg",
            note="Converts mg/kg to ug/kg. Analytical method may still differ from the OBIC CaCl2 extraction column.",
        ),
    ],
    "A_ZN_CC": [
        "zinc_cacl2_ug_per_kg",
        "zn_cacl2",
        _conversion_alias(
            "chemistry__zinc (mg/kg)",
            "mg_per_kg_to_ug_per_kg",
            source_unit="mg/kg",
            note="Converts mg/kg to ug/kg. Analytical method may still differ from the OBIC CaCl2 extraction column.",
        ),
    ],
    "A_N_RT": [
        "organic_n_mg_per_kg",
        "organic_n",
        "n_rt",
        _conversion_alias(
            "chemistry__total nitrogen (%)",
            "percent_to_mg_per_kg",
            source_unit="%",
            note="Converts nitrogen percentage to mg/kg.",
        ),
    ],
    "A_P_AL": ["p_al_mg_p2o5_per_100g", "p_al", "chemistry__phosphate as p2o5 (mg/100g)"],
    "A_P_CC": ["p_cacl2_mg_p_per_l", "p_cacl2"],
    "A_P_WA": ["p_water_mg_p2o5_per_l", "p_water"],
    "A_MG_CC": [
        "magnesium_cacl2_mg_per_kg",
        "mg_cacl2",
        _conversion_alias(
            "chemistry__magnesium (mg/100g)",
            "mg_per_100g_to_mg_per_kg",
            source_unit="mg/100g",
            note="Converts mg/100g to mg/kg. Analytical method may still differ from the OBIC column.",
        ),
    ],
    "A_N_PMN": ["potentially_mineralizable_n_mg_per_kg", "pmn"],
    "A_S_RT": [
        _conversion_alias(
            "chemistry__sulphur (mg/100 g)",
            "mg_per_100g_to_mg_per_kg",
            source_unit="mg/100 g",
            note="Converts mg/100g to mg/kg.",
        ),
    ],
    "B_GWL_GLG": ["glg_cm"],
    "B_GWL_GHG": ["ghg_cm"],
    "B_Z_CRIT": ["zcrit_cm"],
    "B_SC_WENR": ["compaction_risk"],
}

_MEASUREMENT_COLUMN_TO_INTERNAL_NAMES: dict[str, tuple[str, ...]] = {
    "ID": ("ID",),
    "B_LU_BRP": ("B_LU_BRP", "crop_code"),
    "B_SOILTYPE_AGR": ("B_SOILTYPE_AGR", "soil_code"),
    "A_CLAY_MI": ("clay_pct",),
    "A_SAND_MI": ("sand_pct",),
    "A_SILT_MI": ("silt_pct",),
    "A_SOM_LOI": ("organic_matter_pct",),
    "A_CN_FR": ("carbon_nitrogen_ratio",),
    "A_PH_CC": ("ph_cacl2",),
    "A_CEC_CO": ("cation_exchange_capacity_mmolc_per_kg",),
    "A_K_CO_PO": ("potassium_occupancy_pct",),
    "A_K_CC": ("potassium_cacl2_mg_per_kg",),
    "A_CA_CO_PO": ("calcium_occupancy_pct",),
    "A_MG_CO_PO": ("magnesium_occupancy_pct",),
    "A_MN_CC": ("manganese_cacl2_ug_per_kg",),
    "A_CU_CC": ("copper_cacl2_ug_per_kg",),
    "A_ZN_CC": ("zinc_cacl2_ug_per_kg",),
    "A_N_RT": ("organic_n_mg_per_kg",),
    "A_P_AL": ("p_al_mg_p2o5_per_100g",),
    "A_P_CC": ("p_cacl2_mg_p_per_l",),
    "A_P_WA": ("p_water_mg_p2o5_per_l",),
    "A_MG_CC": ("magnesium_cacl2_mg_per_kg",),
    "A_N_PMN": ("potentially_mineralizable_n_mg_per_kg",),
    "B_GWL_GLG": ("glg_cm",),
    "B_GWL_GHG": ("ghg_cm",),
    "B_Z_CRIT": ("zcrit_cm",),
    "B_SC_WENR": ("compaction_risk",),
}


@dataclass(frozen=True)
class CropNameMatch:
    crop_code: BrpCropCode
    crop_name_en: str
    crop_name_nl: str
    score: float


@dataclass(frozen=True)
class PropertyAliasSpec:
    match: str
    conversion: str = "identity"
    factor: float | None = None
    source_unit: str = ""
    note: str = ""


@dataclass(frozen=True)
class FunctionRunSpec:
    module_name: str
    function_name: str
    output_key: str
    input_aliases: dict[str, tuple[str, ...]] = field(default_factory=dict)


_CONVERSION_FACTORS: dict[str, float] = {
    "identity": 1.0,
    "mg_per_kg_to_ug_per_kg": 1000.0,
    "mg_per_100g_to_mg_per_kg": 10.0,
    "percent_to_mg_per_kg": 10000.0,
    "percent_inorganic_carbon_to_percent_caco3": 100.0 / 12.0,
}

_SOIL_TYPE_CODE_ALIASES: dict[str, AgriculturalSoilTypeCode] = {
    "chn21": AgriculturalSoilTypeCode.COVER_SAND,
    "chn21g": AgriculturalSoilTypeCode.COVER_SAND,
    "hd21": AgriculturalSoilTypeCode.COVER_SAND,
    "hd21g": AgriculturalSoilTypeCode.COVER_SAND,
    "hn21": AgriculturalSoilTypeCode.COVER_SAND,
    "hn21g": AgriculturalSoilTypeCode.COVER_SAND,
    "hn23": AgriculturalSoilTypeCode.COVER_SAND,
    "zez23": AgriculturalSoilTypeCode.COVER_SAND,
    "pzg23": AgriculturalSoilTypeCode.VALLEY_SOIL,
    "pzn21g": AgriculturalSoilTypeCode.VALLEY_SOIL,
    "pzn23": AgriculturalSoilTypeCode.VALLEY_SOIL,
    "pzn30": AgriculturalSoilTypeCode.VALLEY_SOIL,
    "gmn53c": AgriculturalSoilTypeCode.SEA_CLAY,
    "mn15a": AgriculturalSoilTypeCode.SEA_CLAY,
    "mn15c": AgriculturalSoilTypeCode.SEA_CLAY,
    "mn25a": AgriculturalSoilTypeCode.SEA_CLAY,
    "mn25av": AgriculturalSoilTypeCode.SEA_CLAY,
    "mn35a": AgriculturalSoilTypeCode.SEA_CLAY,
    "mn86cv": AgriculturalSoilTypeCode.SEA_CLAY,
    "ivp": AgriculturalSoilTypeCode.PEAT,
    "ivz": AgriculturalSoilTypeCode.PEAT,
    "vs": AgriculturalSoilTypeCode.PEAT,
    "zvc": AgriculturalSoilTypeCode.PEAT,
    "iwp": AgriculturalSoilTypeCode.PEATY_CLAY,
    "iwz": AgriculturalSoilTypeCode.PEATY_CLAY,
    "zwz": AgriculturalSoilTypeCode.PEATY_CLAY,
    "zwzx": AgriculturalSoilTypeCode.PEATY_CLAY,
}


_SCALAR_FUNCTION_SPECS: tuple[FunctionRunSpec, ...] = (
    FunctionRunSpec("bulk_density", "calc_bulk_density", "bulk_density_kg_per_m3"),
    FunctionRunSpec("root_depth", "calc_root_depth", "root_depth_m"),
    FunctionRunSpec("organic_carbon", "calc_organic_carbon", "organic_carbon_kg_per_ha"),
    FunctionRunSpec("cec", "calc_cec", "cec_index"),
    FunctionRunSpec("cec", "calc_aggregate_stability", "aggregate_stability_distance"),
    FunctionRunSpec("cec", "ind_cec", "cec_score"),
    FunctionRunSpec("cec", "ind_aggregate_stability", "aggregate_stability_score"),
    FunctionRunSpec("crumbleability", "calc_crumbleability", "crumbleability_index"),
    FunctionRunSpec("crumbleability", "ind_crumbleability", "crumbleability_score"),
    FunctionRunSpec("sealing", "calc_sealing_risk", "sealing_risk"),
    FunctionRunSpec("sealing", "ind_sealing", "sealing_score"),
    FunctionRunSpec("resistance", "ind_resistance", "resistance_score"),
    FunctionRunSpec("waterretention", "calc_waterretention", "waterretention_value"),
    FunctionRunSpec(
        "waterretention", "ind_waterretention", "waterretention_score", {"value": ("waterretention_value",)}
    ),
    FunctionRunSpec("groundwater_recharge", "calc_permeability", "permeability_cm_per_day"),
    FunctionRunSpec("groundwater_recharge", "ind_permeability", "permeability_score"),
    FunctionRunSpec("precipitation_surplus", "calc_psp", "precipitation_surplus_mm"),
    FunctionRunSpec("precipitation_surplus", "ind_psp", "precipitation_surplus_score"),
    FunctionRunSpec("phosphate_availability", "calc_phosphate_availability", "phosphate_index"),
    FunctionRunSpec("phosphate_availability", "ind_phosphate_availability", "phosphate_score"),
    FunctionRunSpec("ph", "calc_ph_delta", "ph_delta"),
    FunctionRunSpec("ph", "ind_ph", "ph_score"),
    FunctionRunSpec("potassium", "calc_potassium_availability", "potassium_index"),
    FunctionRunSpec("potassium", "ind_potassium", "potassium_score"),
    FunctionRunSpec("magnesium", "calc_magnesium_availability", "magnesium_index"),
    FunctionRunSpec("magnesium", "ind_magnesium", "magnesium_score"),
    FunctionRunSpec("metals", "calc_copper_availability", "copper_index"),
    FunctionRunSpec("metals", "calc_zinc_availability", "zinc_index"),
    FunctionRunSpec("metals", "ind_copper", "copper_score"),
    FunctionRunSpec("metals", "ind_zinc", "zinc_score"),
    FunctionRunSpec("nitrogen", "calc_nlv", "nitrogen_supply_index"),
    FunctionRunSpec("nitrogen", "ind_nitrogen", "nitrogen_score"),
    FunctionRunSpec("pmn", "calc_pmn", "pmn_index"),
    FunctionRunSpec("pmn", "ind_pmn", "pmn_score"),
    FunctionRunSpec("sombalance", "calc_sombalance", "sombalance"),
    FunctionRunSpec("workability", "calc_workability", "relative_season_length"),
    FunctionRunSpec("workability", "ind_workability", "workability_score"),
    FunctionRunSpec("compaction", "ind_compaction", "compaction_score"),
    FunctionRunSpec("winderodibility", "calc_winderodibility", "wind_erodibility_factor"),
    FunctionRunSpec("winderodibility", "ind_winderodibility", "wind_erodibility_score"),
)


def _normalize_token(value: str) -> str:
    if value.endswith("ies") and len(value) > 4:
        return value[:-3] + "y"
    if value.endswith("es") and len(value) > 4:
        return value[:-2]
    if value.endswith("s") and len(value) > 4:
        return value[:-1]
    return value


def _normalize_lookup_text(value: str) -> str:
    value = unicodedata.normalize("NFKD", value)
    value = value.encode("ascii", "ignore").decode("ascii").lower()
    value = value.replace("&", " and ")
    value = re.sub(r"[^a-z0-9]+", " ", value)
    tokens = [_normalize_token(token) for token in value.split() if token]
    return " ".join(tokens)


def _candidate_score(query: str, candidate: str) -> float:
    query_tokens = query.split()
    candidate_tokens = candidate.split()
    token_query = " ".join(sorted(query_tokens))
    token_candidate = " ".join(sorted(candidate_tokens))
    overlap = len(set(query_tokens) & set(candidate_tokens)) / max(len(set(query_tokens)), len(set(candidate_tokens)))
    score = max(
        SequenceMatcher(a=query, b=candidate).ratio(),
        SequenceMatcher(a=token_query, b=token_candidate).ratio(),
        overlap,
    )
    if query == candidate:
        return 1.0
    if set(query_tokens) <= set(candidate_tokens) or set(candidate_tokens) <= set(query_tokens):
        score = max(score, 0.92)
    if query in candidate or candidate in query:
        score = max(score, min(len(query), len(candidate)) / max(len(query), len(candidate)))
    return score


@cache
def _english_crop_name_index() -> tuple[tuple[str, CropNameRecord], ...]:
    return tuple((_normalize_lookup_text(record.name_en), record) for record in load_crop_names().values())


def find_crop_code_by_english_name(crop_name_en: str, minimum_score: float = 0.6) -> CropNameMatch:
    assert crop_name_en.strip(), "English crop name query must not be empty."
    assert 0.0 <= minimum_score <= 1.0
    query = _normalize_lookup_text(crop_name_en)
    best_record: CropNameRecord | None = None
    best_score = -1.0
    for normalized_name, record in _english_crop_name_index():
        score = _candidate_score(query, normalized_name)
        if score > best_score:
            best_record = record
            best_score = score
    assert best_record is not None and best_score >= minimum_score, "No close English crop name match found."
    return CropNameMatch(
        crop_code=best_record.code,
        crop_name_en=best_record.name_en,
        crop_name_nl=best_record.name_nl,
        score=best_score,
    )


def _helpers_root() -> Path:
    return Path(__file__).resolve().parent


def default_property_alias_config_path() -> Path:
    return _helpers_root() / "geojson_property_aliases.json"


def _write_json(path: Path, payload: object) -> None:
    path.write_text(json.dumps(payload, indent=2, ensure_ascii=True) + "\n")


@cache
def _measurement_columns() -> tuple[str, ...]:
    return tuple(sorted(load_measurement_column_descriptions()))


def _default_property_aliases() -> dict[str, list[object]]:
    aliases: dict[str, list[object]] = {"ID": ["ID", *_EXTRA_PROPERTY_ALIASES["ID"]]}
    for column_name in _measurement_columns():
        values = [column_name]
        for alias in _EXTRA_PROPERTY_ALIASES.get(column_name, []):
            if alias not in values:
                values.append(alias)
        aliases[column_name] = values
    return aliases


def _variable_metadata(variable_name: str) -> dict[str, str]:
    if variable_name == "ID":
        return {
            "variable": "ID",
            "description_en": "Feature identifier",
            "description_nl": "Feature identifier",
            "unit": "-",
            "method": "",
        }
    record = load_measurement_column_descriptions()[variable_name]
    return {
        "variable": record.column,
        "description_en": record.description_en,
        "description_nl": record.description_nl,
        "unit": record.unit or "-",
        "method": record.method,
    }


@cache
def known_geojson_input_variables() -> tuple[str, ...]:
    return ("ID", *_measurement_columns())


def _normalize_alias_spec(value: object) -> PropertyAliasSpec:
    if isinstance(value, str):
        assert value.strip(), "Alias matches must be non-empty strings."
        return PropertyAliasSpec(match=value)
    assert isinstance(value, dict), "Alias entries must be strings or objects."
    match = str(value.get("match", "")).strip()
    assert match, "Alias objects must define a non-empty 'match' value."
    conversion = str(value.get("conversion", "identity"))
    assert conversion in _CONVERSION_FACTORS or conversion == "multiply", (
        f"Unsupported alias conversion '{conversion}'."
    )
    factor_value = value.get("factor")
    factor = None if factor_value in {None, ""} else float(factor_value)
    if conversion == "multiply":
        assert factor is not None, "Conversion 'multiply' requires a numeric factor."
    return PropertyAliasSpec(
        match=match,
        conversion=conversion,
        factor=factor,
        source_unit=str(value.get("source_unit", "")),
        note=str(value.get("note", "")),
    )


def _conversion_factor(alias_spec: PropertyAliasSpec) -> float:
    if alias_spec.conversion == "multiply":
        assert alias_spec.factor is not None, "Conversion 'multiply' requires a factor."
        return alias_spec.factor
    return _CONVERSION_FACTORS[alias_spec.conversion]


def _conversion_details(alias_spec: PropertyAliasSpec, target_variable: str) -> dict[str, object]:
    metadata = _variable_metadata(target_variable)
    factor = _conversion_factor(alias_spec)
    return {
        "source_alias": alias_spec.match,
        "source_unit": alias_spec.source_unit or "-",
        "target_unit": metadata["unit"],
        "conversion": alias_spec.conversion,
        "conversion_factor": factor,
        "conversion_note": alias_spec.note,
    }


def _normalize_soil_type_lookup(value: str) -> str:
    return re.sub(r"[^a-z0-9_]+", "", value.strip().lower())


def _coerce_soil_type_code(value: str) -> AgriculturalSoilTypeCode | str:
    normalized_value = _normalize_soil_type_lookup(value)
    if not normalized_value:
        return value.strip()
    for soil_code in AgriculturalSoilTypeCode:
        if normalized_value in {
            _normalize_soil_type_lookup(soil_code.value),
            _normalize_soil_type_lookup(soil_code.name),
        }:
            return soil_code
    return _SOIL_TYPE_CODE_ALIASES.get(normalized_value, value.strip())


def ensure_property_alias_config(path: Path | None = None) -> Path:
    config_path = default_property_alias_config_path() if path is None else Path(path)
    if not config_path.exists():
        _write_json(config_path, _default_property_aliases())
    return config_path


def load_property_aliases(path: Path | None = None) -> dict[str, list[PropertyAliasSpec]]:
    config_path = ensure_property_alias_config(path)
    payload = json.loads(config_path.read_text())
    assert isinstance(payload, dict), "Alias config must be a JSON object."
    known_variables = set(known_geojson_input_variables())
    aliases: dict[str, list[PropertyAliasSpec]] = {}
    for variable_name, matches in payload.items():
        assert isinstance(variable_name, str) and variable_name.strip(), "Alias config keys must be non-empty strings."
        assert variable_name in known_variables, (
            f"Alias config key '{variable_name}' is not a supported measured input variable."
        )
        assert isinstance(matches, list), "Alias config values must be lists."
        aliases[variable_name] = [_normalize_alias_spec(match) for match in matches]
    return aliases


@cache
def _function_by_spec(module_name: str, function_name: str) -> Any:
    module = importlib.import_module(f".{module_name}", __package__)
    return getattr(module, function_name)


def _build_alias_index(alias_config: dict[str, list[PropertyAliasSpec]]) -> dict[str, tuple[str, PropertyAliasSpec]]:
    alias_index: dict[str, tuple[str, PropertyAliasSpec]] = {}
    for variable_name in known_geojson_input_variables():
        alias_index[_normalize_lookup_text(variable_name)] = (variable_name, PropertyAliasSpec(match=variable_name))
    for variable_name, aliases in alias_config.items():
        for alias in aliases:
            normalized_alias = _normalize_lookup_text(alias.match)
            existing = alias_index.get(normalized_alias)
            assert existing is None or existing[0] == variable_name, (
                f"Alias '{alias.match}' is ambiguous between '{existing[0] if existing else None}' and '{variable_name}'."
            )
            alias_index[normalized_alias] = (variable_name, alias)
    return alias_index


def _suggest_variables(property_name: str, limit: int = 5) -> list[str]:
    normalized_name = _normalize_lookup_text(property_name)
    scored = []
    for variable_name in known_geojson_input_variables():
        score = _candidate_score(normalized_name, _normalize_lookup_text(variable_name))
        scored.append((score, variable_name))
    scored.sort(key=lambda item: (-item[0], item[1]))
    return [variable_name for score, variable_name in scored[:limit] if score > 0.25]


def match_geojson_properties(
    feature_collection: dict[str, object], alias_config: dict[str, list[PropertyAliasSpec]]
) -> dict[str, object]:
    features = feature_collection.get("features")
    assert isinstance(features, list), "GeoJSON FeatureCollection must contain a features list."
    property_counts: Counter[str] = Counter()
    for feature in features:
        assert isinstance(feature, dict) and feature.get("type") == "Feature", (
            "GeoJSON features must be Feature objects."
        )
        properties = feature.get("properties", {})
        assert isinstance(properties, dict), "GeoJSON feature properties must be objects."
        property_counts.update(str(key) for key in properties)
    alias_index = _build_alias_index(alias_config)
    matched_properties: dict[str, dict[str, object]] = {}
    unmatched_properties: list[dict[str, object]] = []
    for property_name, count in sorted(property_counts.items()):
        matched_alias = alias_index.get(_normalize_lookup_text(property_name))
        if matched_alias is None:
            unmatched_properties.append(
                {
                    "property": property_name,
                    "count": count,
                    "suggested_variables": [
                        _variable_metadata(variable_name) for variable_name in _suggest_variables(property_name)
                    ],
                }
            )
            continue
        variable_name, alias_spec = matched_alias
        matched_properties[property_name] = {"variable": variable_name, "alias_spec": alias_spec}
    return {
        "matched_properties": matched_properties,
        "unmatched_properties": unmatched_properties,
        "property_counts": dict(property_counts),
    }


def _report_path(geojson_path: Path, affix: str, suffix: str) -> Path:
    return geojson_path.with_name(f"{geojson_path.stem}.{affix}{suffix}")


def write_property_matching_reports(
    geojson_path: Path,
    match_result: dict[str, object],
    alias_config_path: Path,
) -> tuple[Path, Path]:
    matched_path = _report_path(geojson_path, "property-matches", ".json")
    unmatched_path = _report_path(geojson_path, "unmatched-properties", ".json")
    matched_properties = match_result["matched_properties"]
    property_counts = match_result["property_counts"]
    _write_json(
        matched_path,
        {
            "alias_config_path": str(alias_config_path),
            "matched_properties": [
                {
                    "property": property_name,
                    **_variable_metadata(matched["variable"]),
                    **_conversion_details(matched["alias_spec"], matched["variable"]),
                    "count": property_counts[property_name],
                }
                for property_name, matched in sorted(matched_properties.items())
            ],
        },
    )
    _write_json(
        unmatched_path,
        {
            "alias_config_path": str(alias_config_path),
            "known_variables": [_variable_metadata(variable_name) for variable_name in known_geojson_input_variables()],
            "unmatched_properties": match_result["unmatched_properties"],
        },
    )
    return matched_path, unmatched_path


def _coerce_scalar_value(variable_name: str, value: object) -> object:
    if isinstance(value, str):
        stripped = value.strip()
        lowered = stripped.lower()
        if variable_name in {"B_SOILTYPE_AGR", "soil_code"}:
            return _coerce_soil_type_code(stripped)
        if lowered in {"true", "yes", "y"}:
            return True
        if lowered in {"false", "no", "n"}:
            return False
        if lowered.isdigit() or (lowered.startswith("-") and lowered[1:].isdigit()):
            numeric_value = int(lowered)
            if variable_name in {"crop_code", "B_LU_BRP"}:
                return numeric_value
            return numeric_value
        try:
            return float(stripped)
        except ValueError:
            if variable_name in {"crop_code", "B_LU_BRP"}:
                try:
                    return int(find_crop_code_by_english_name(stripped).crop_code)
                except AssertionError:
                    return stripped
            return stripped
    return value


def _apply_alias_conversion(alias_spec: PropertyAliasSpec, value: object) -> object:
    if alias_spec.conversion == "identity":
        return value
    if not isinstance(value, (int, float)) or isinstance(value, bool):
        return value
    return float(value) * _conversion_factor(alias_spec)


def _canonicalize_feature_properties(
    properties: dict[str, object],
    matched_properties: dict[str, dict[str, object]],
) -> tuple[dict[str, object], dict[str, list[str]]]:
    canonical: dict[str, object] = {}
    conflicts: dict[str, list[str]] = {}

    def assign(target_name: str, source_property: str, source_value: object) -> None:
        if target_name in canonical and canonical[target_name] != source_value:
            conflicts.setdefault(target_name, []).append(source_property)
            return
        canonical[target_name] = source_value

    for property_name, value in properties.items():
        match_info = matched_properties.get(str(property_name))
        if match_info is None:
            continue
        measurement_column = str(match_info["variable"])
        alias_spec = match_info["alias_spec"]
        assert isinstance(alias_spec, PropertyAliasSpec)
        coerced_value = _coerce_scalar_value(measurement_column, value)
        coerced_value = _apply_alias_conversion(alias_spec, coerced_value)
        assign(measurement_column, str(property_name), coerced_value)
        for internal_name in _MEASUREMENT_COLUMN_TO_INTERNAL_NAMES.get(measurement_column, ()):
            assign(internal_name, str(property_name), coerced_value)
    return canonical, conflicts


def _resolve_parameter_value(
    parameter_name: str,
    available_values: dict[str, object],
    input_aliases: dict[str, tuple[str, ...]],
) -> tuple[bool, object | None]:
    if parameter_name in available_values:
        return True, available_values[parameter_name]
    for alias_name in input_aliases.get(parameter_name, ()):
        if alias_name in available_values:
            return True, available_values[alias_name]
    return False, None


def _is_single_numeric(value: object) -> bool:
    return isinstance(value, (int, float)) and not isinstance(value, bool) and isfinite(float(value))


def _run_scalar_functions(available_values: dict[str, object]) -> dict[str, object]:
    computed_values: dict[str, object] = {}
    progress = True
    while progress:
        progress = False
        for spec in _SCALAR_FUNCTION_SPECS:
            if spec.output_key in available_values:
                continue
            function = _function_by_spec(spec.module_name, spec.function_name)
            signature = inspect.signature(function)
            kwargs: dict[str, object] = {}
            missing_required = False
            for parameter in signature.parameters.values():
                if parameter.kind not in {inspect.Parameter.POSITIONAL_OR_KEYWORD, inspect.Parameter.KEYWORD_ONLY}:
                    missing_required = True
                    break
                found, value = _resolve_parameter_value(parameter.name, available_values, spec.input_aliases)
                if found:
                    kwargs[parameter.name] = value
                    continue
                if parameter.default is inspect._empty:
                    missing_required = True
                    break
            if missing_required:
                continue
            try:
                result = function(**kwargs)
            except (AssertionError, NotImplementedError, OverflowError, TypeError, ValueError):
                continue
            if not _is_single_numeric(result):
                continue
            available_values[spec.output_key] = float(result)
            computed_values[spec.output_key] = float(result)
            progress = True
    return computed_values


def _flatten_bkp_recommendations(recommendations: list[dict[str, object]], top_n: int) -> dict[str, object]:
    flattened: dict[str, object] = {}
    if not recommendations:
        return flattened
    flattened["BKP_STATUS"] = recommendations[0].get("status")
    flattened["BKP_USED_INDICATORS"] = recommendations[0].get("USED_INDICATORS")
    flattened["BKP_USED_INDICATOR_COUNT"] = recommendations[0].get("USED_INDICATOR_COUNT")
    flattened["BKP_SKIPPED_INDICATORS"] = recommendations[0].get("SKIPPED_INDICATORS")
    flattened["BKP_MISSING_GROUPS"] = recommendations[0].get("MISSING_GROUPS")
    if recommendations[0].get("message") is not None:
        flattened["BKP_MESSAGE"] = recommendations[0]["message"]
    for row in recommendations:
        order = row.get("order")
        if not isinstance(order, int) or order < 1 or order > top_n:
            continue
        flattened[f"BKP_MEASURE_{order}"] = row.get("measure_code")
        flattened[f"BKP_RECOMMENDATION_{order}"] = row.get("recommendation")
        flattened[f"BKP_SCORE_{order}"] = row.get("score_total")
    return flattened


def _empty_grouped_recommendations(
    bkp_recommendations: list[dict[str, object]],
) -> dict[str, object]:
    first_row = bkp_recommendations[0] if bkp_recommendations else {}
    status = first_row.get("status")
    data_status = first_row.get("DATA_STATUS")
    if data_status is None and isinstance(status, str) and status.startswith(("invalid", "no_rule_context")):
        data_status = "invalid"
    summary: dict[str, object] = {
        "DATA_STATUS": data_status,
        "USED_INDICATORS": first_row.get("USED_INDICATORS"),
        "USED_INDICATOR_COUNT": first_row.get("USED_INDICATOR_COUNT", 0),
        "SKIPPED_INDICATORS": first_row.get("SKIPPED_INDICATORS"),
        "MISSING_GROUPS": first_row.get("MISSING_GROUPS"),
    }
    for prefix in ("RM_C", "RM_P", "RM_B"):
        for index in range(1, 4):
            summary[f"{prefix}_{index}"] = None
    return summary


def _build_recommendation_properties(canonical_values: dict[str, object]) -> dict[str, object]:
    adapted_scores = adapt_field_scores_for_recommendations(canonical_values)
    bkp_recommendations = obic_recommendations_bkp(adapted_scores, top_n=5)
    measure_rows = obic_evalmeasure(adapted_scores)
    if measure_rows:
        grouped_recommendations = obic_recommendations(measure_rows)[0]
        recommendation_properties = {key: value for key, value in grouped_recommendations.items() if key != "ID"}
    else:
        recommendation_properties = _empty_grouped_recommendations(bkp_recommendations)
    recommendation_properties.update(_flatten_bkp_recommendations(bkp_recommendations, top_n=5))
    return recommendation_properties


def _load_feature_collection(path: Path) -> dict[str, object]:
    payload = json.loads(path.read_text())
    assert payload.get("type") == "FeatureCollection", "GeoJSON input must be a FeatureCollection."
    assert isinstance(payload.get("features"), list), "GeoJSON FeatureCollection must contain a features list."
    return payload


def _save_feature_collection(path: Path, payload: dict[str, object]) -> None:
    _write_json(path, payload)


def _wait_for_user_signal(
    alias_config_path: Path, unmatched_path: Path, unmatched_properties: list[dict[str, object]]
) -> str:
    print(
        f"Unmatched properties were written to {unmatched_path}. "
        f"Update {alias_config_path} and press Enter to retry, type 'done' to continue, or 'quit' to stop."
    )
    for row in unmatched_properties[:8]:
        property_name = row["property"]
        print(f"- {property_name}")
        suggestions = row.get("suggested_variables", [])
        if not isinstance(suggestions, list) or not suggestions:
            continue
        for suggestion in suggestions[:3]:
            if not isinstance(suggestion, dict):
                continue
            unit = suggestion.get("unit") or "-"
            print(f"  {suggestion['variable']}: {suggestion['description_en']} [{unit}]")
    response = input("> ").strip().lower()
    if response in {"quit", "q", "stop"}:
        return "quit"
    if response in {"done", "d", "continue"}:
        return "done"
    return "retry"


def _computed_output_path(geojson_path: Path) -> Path:
    return _report_path(geojson_path, "obi", ".geojson")


def _recommendation_output_path(geojson_path: Path) -> Path:
    return _report_path(geojson_path, "obi.recommendations", ".geojson")


def run_geojson_obic_pipeline(
    geojson_path: str | Path,
    alias_config_path: str | Path | None = None,
    append_properties: bool = False,
    interactive: bool = True,
) -> dict[str, object]:
    input_path = Path(geojson_path)
    alias_path = ensure_property_alias_config(None if alias_config_path is None else Path(alias_config_path))
    feature_collection = _load_feature_collection(input_path)
    while True:
        alias_config = load_property_aliases(alias_path)
        match_result = match_geojson_properties(feature_collection, alias_config)
        matched_path, unmatched_path = write_property_matching_reports(input_path, match_result, alias_path)
        unmatched_properties = match_result["unmatched_properties"]
        if not unmatched_properties:
            break
        if not interactive:
            break
        signal = _wait_for_user_signal(alias_path, unmatched_path, unmatched_properties)
        if signal == "quit":
            return {
                "status": "stopped_for_manual_matching",
                "feature_count": len(feature_collection["features"]),
                "alias_config_path": str(alias_path),
                "matched_report_path": str(matched_path),
                "unmatched_report_path": str(unmatched_path),
                "matched_property_count": len(match_result["matched_properties"]),
                "unmatched_property_count": len(unmatched_properties),
            }
        if signal == "done":
            break

    computed_feature_collection = deepcopy(feature_collection)
    recommendation_feature_collection = deepcopy(feature_collection)
    computed_property_names: set[str] = set()
    recommendation_property_names: set[str] = set()
    total_numeric_values = 0
    conflict_count = 0
    for computed_feature, recommendation_feature in zip(
        computed_feature_collection["features"],
        recommendation_feature_collection["features"],
        strict=True,
    ):
        properties = computed_feature.get("properties", {})
        assert isinstance(properties, dict)
        canonical_values, conflicts = _canonicalize_feature_properties(properties, match_result["matched_properties"])
        conflict_count += sum(len(items) for items in conflicts.values())
        computed_values = _run_scalar_functions(canonical_values)
        recommendation_values = _build_recommendation_properties(canonical_values)
        recommendation_properties = recommendation_feature.get("properties", {})
        assert isinstance(recommendation_properties, dict)
        for key, value in computed_values.items():
            properties[key] = value
            computed_property_names.add(key)
            total_numeric_values += 1
        if "ID" in canonical_values:
            computed_feature["properties"]["ID"] = canonical_values["ID"]
            recommendation_properties["ID"] = canonical_values["ID"]
        if "B_LU_BRP" in canonical_values:
            computed_feature["properties"]["B_LU_BRP"] = canonical_values["B_LU_BRP"]
            recommendation_properties["B_LU_BRP"] = canonical_values["B_LU_BRP"]
        if "B_SOILTYPE_AGR" in canonical_values:
            computed_feature["properties"]["B_SOILTYPE_AGR"] = canonical_values["B_SOILTYPE_AGR"]
            recommendation_properties["B_SOILTYPE_AGR"] = canonical_values["B_SOILTYPE_AGR"]
        for key, value in recommendation_values.items():
            computed_feature["properties"][key] = value
            recommendation_properties[key] = value
            recommendation_property_names.add(key)

    if append_properties:
        _save_feature_collection(input_path, computed_feature_collection)
        computed_output_path = input_path
    else:
        computed_output_path = _computed_output_path(input_path)
        _save_feature_collection(computed_output_path, computed_feature_collection)

    recommendation_output_path = _recommendation_output_path(input_path)
    _save_feature_collection(recommendation_output_path, recommendation_feature_collection)

    return {
        "status": "completed",
        "feature_count": len(feature_collection["features"]),
        "alias_config_path": str(alias_path),
        "matched_report_path": str(matched_path),
        "unmatched_report_path": str(unmatched_path),
        "matched_property_count": len(match_result["matched_properties"]),
        "unmatched_property_count": len(match_result["unmatched_properties"]),
        "computed_output_path": str(computed_output_path),
        "recommendation_output_path": str(recommendation_output_path),
        "append_properties": append_properties,
        "computed_numeric_value_count": total_numeric_values,
        "computed_properties": sorted(computed_property_names),
        "recommendation_properties": sorted(recommendation_property_names),
        "matching_conflict_count": conflict_count,
    }


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description="Run the Python OBI helper on a GeoJSON FeatureCollection.")
    parser.add_argument("geojson_path", help="Path to the input GeoJSON FeatureCollection.")
    parser.add_argument(
        "--alias-config",
        default=str(default_property_alias_config_path()),
        help="JSON file with variable -> [possible matches] mappings.",
    )
    parser.add_argument(
        "--append-props",
        action="store_true",
        help="Write computed numeric outputs back into the source GeoJSON instead of a separate .obi.geojson file.",
    )
    parser.add_argument(
        "--non-interactive",
        action="store_true",
        help="Do not wait for manual alias updates when unmatched properties remain.",
    )
    args = parser.parse_args(argv)
    overview = run_geojson_obic_pipeline(
        args.geojson_path,
        alias_config_path=args.alias_config,
        append_properties=args.append_props,
        interactive=not args.non_interactive,
    )
    print(json.dumps(overview, indent=2, ensure_ascii=True))
    return 0


__all__ = [
    "CropNameMatch",
    "PropertyAliasSpec",
    "default_property_alias_config_path",
    "ensure_property_alias_config",
    "find_crop_code_by_english_name",
    "load_property_aliases",
    "main",
    "match_geojson_properties",
    "run_geojson_obic_pipeline",
    "write_property_matching_reports",
]


if __name__ == "__main__":
    raise SystemExit(main())
