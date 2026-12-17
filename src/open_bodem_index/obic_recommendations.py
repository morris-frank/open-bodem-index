from __future__ import annotations

from collections import defaultdict
from collections.abc import Mapping, Sequence
from dataclasses import dataclass
from math import isfinite, log

from .data import RecommendationRuleRecord, crop_record, load_recom_obic, load_recom_obic_bkp, soil_record
from .types import AgriculturalSoilTypeCode, BrpCropCode

_GROUP_COLUMNS = ("M_S_C", "M_S_P", "M_S_B")
_GROUP_LABELS = {
    "M_S_C": "chemical",
    "M_S_P": "physical",
    "M_S_B": "biological",
}
_RECOMMENDATION_BASE_ALIASES = {
    "id": "ID",
    "field_id": "ID",
    "parcel_id": "ID",
    "crop_code": "B_LU_BRP",
    "brp_crop_code": "B_LU_BRP",
    "soil_code": "B_SOILTYPE_AGR",
    "soil_type_code": "B_SOILTYPE_AGR",
    "agricultural_soil_type_code": "B_SOILTYPE_AGR",
}
_RECOMMENDATION_INDICATOR_ALIASES = {
    "nitrogen_score": "I_C_N",
    "nitrogen_indicator": "I_C_N",
    "phosphate_score": "I_C_P",
    "phosphate_indicator": "I_C_P",
    "phosphorus_score": "I_C_P",
    "phosphorus_indicator": "I_C_P",
    "potassium_score": "I_C_K",
    "potassium_indicator": "I_C_K",
    "magnesium_score": "I_C_MG",
    "magnesium_indicator": "I_C_MG",
    "sulfur_score": "I_C_S",
    "sulfur_indicator": "I_C_S",
    "ph_score": "I_C_PH",
    "ph_indicator": "I_C_PH",
    "cec_score": "I_C_CEC",
    "cec_indicator": "I_C_CEC",
    "copper_score": "I_C_CU",
    "copper_indicator": "I_C_CU",
    "zinc_score": "I_C_ZN",
    "zinc_indicator": "I_C_ZN",
    "crumbleability_score": "I_P_CR",
    "crumbleability_indicator": "I_P_CR",
    "sealing_score": "I_P_SE",
    "sealing_indicator": "I_P_SE",
    "drought_stress_score": "I_P_DS",
    "drought_stress_indicator": "I_P_DS",
    "drought_waterstress_score": "I_P_DS",
    "dry_waterstress_score": "I_P_DS",
    "wetness_stress_score": "I_P_WS",
    "wetness_stress_indicator": "I_P_WS",
    "wet_waterstress_score": "I_P_WS",
    "waterlogging_stress_score": "I_P_WS",
    "wind_erodibility_score": "I_P_DU",
    "wind_erodibility_indicator": "I_P_DU",
    "compaction_score": "I_P_CO",
    "compaction_indicator": "I_P_CO",
    "subsoil_compaction_score": "I_P_CO",
    "waterretention_score": "I_P_WRI",
    "waterretention_indicator": "I_P_WRI",
    "water_retention_score": "I_P_WRI",
    "water_retention_indicator": "I_P_WRI",
    "aggregate_stability_score": "I_P_CEC",
    "aggregate_stability_indicator": "I_P_CEC",
    "workability_score": "I_P_WO",
    "workability_indicator": "I_P_WO",
    "bcs_score": "I_P_BC",
    "bcs_indicator": "I_P_BC",
    "bodemconditiescore_score": "I_P_BC",
    "resistance_score": "I_B_DI",
    "resistance_indicator": "I_B_DI",
    "pmn_score": "I_B_SF",
    "pmn_indicator": "I_B_SF",
    "soil_biodiversity_score": "I_B_SB",
    "soil_biodiversity_indicator": "I_B_SB",
    "nematode_score": "I_B_NEM",
    "nematode_indicator": "I_B_NEM",
    "surface_water_n_retention_score": "I_E_SW_NRET",
    "surface_water_n_retention_indicator": "I_E_SW_NRET",
}


@dataclass(frozen=True)
class _ParcelContext:
    parcel_id: int | str
    crop_code: BrpCropCode
    soil_code: AgriculturalSoilTypeCode
    sector: str
    soil_group: str
    scores: dict[str, float]
    group_counts: dict[str, int]
    used_indicators: tuple[str, ...]
    skipped_indicators: tuple[str, ...]
    data_status: str


def adapt_field_scores_for_recommendations(
    field_scores: Mapping[str, object] | Sequence[Mapping[str, object]],
) -> dict[str, object] | list[dict[str, object]]:
    is_single_row = isinstance(field_scores, Mapping)
    rows = _coerce_rows(field_scores)
    adapted_rows: list[dict[str, object]] = []
    for row in rows:
        adapted: dict[str, object] = {}
        for key in ("ID", "B_LU_BRP", "B_SOILTYPE_AGR"):
            if key in row:
                adapted[key] = row[key]
        for key, value in row.items():
            if isinstance(key, str) and (key.startswith(("I_C_", "I_P_", "I_B_", "I_E_"))):
                adapted[key] = value
        for source_key, target_key in _RECOMMENDATION_BASE_ALIASES.items():
            if target_key not in adapted and source_key in row:
                adapted[target_key] = row[source_key]
        for source_key, target_key in _RECOMMENDATION_INDICATOR_ALIASES.items():
            if target_key not in adapted and source_key in row:
                adapted[target_key] = row[source_key]
        adapted_rows.append(adapted)
    return adapted_rows[0] if is_single_row else adapted_rows


def _coerce_rows(dt_score: Mapping[str, object] | Sequence[Mapping[str, object]]) -> list[dict[str, object]]:
    if isinstance(dt_score, Mapping):
        rows = [dict(dt_score)]
    else:
        rows = [dict(row) for row in dt_score]
    assert len(rows) > 0, "At least one score row is required."
    return rows


def _coerce_parallel_values(value: object, length: int) -> list[object | None]:
    if value is None:
        return [None] * length
    if isinstance(value, (str, bytes)) or not isinstance(value, Sequence):
        return [value] * length
    assert len(value) == length, "Parallel input lengths must match the score rows."
    return list(value)


def _is_indicator_column(column_name: str) -> bool:
    return column_name.startswith(("I_C_", "I_P_", "I_B_"))


def _indicator_group(indicator: str) -> str:
    if indicator.startswith("I_C_"):
        return "M_S_C"
    if indicator.startswith("I_P_"):
        return "M_S_P"
    if indicator.startswith("I_B_"):
        return "M_S_B"
    raise AssertionError(f"Unsupported indicator code: {indicator}")


def _measure_effect_column(indicator: str) -> str:
    return indicator.replace("I_", "M_", 1)


def _join_text(values: tuple[str, ...]) -> str | None:
    return ",".join(values) if values else None


def _missing_groups(group_counts: Mapping[str, int]) -> tuple[str, ...]:
    return tuple(_GROUP_LABELS[group] for group in _GROUP_COLUMNS if group_counts.get(group, 0) == 0)


def _prepare_rule_index(
    rules: tuple[RecommendationRuleRecord, ...],
) -> tuple[
    dict[tuple[str, str, str], tuple[RecommendationRuleRecord, ...]],
    dict[tuple[str, str], tuple[RecommendationRuleRecord, ...]],
    frozenset[str],
]:
    rules_by_key: dict[tuple[str, str, str], list[RecommendationRuleRecord]] = defaultdict(list)
    measures_by_context: dict[tuple[str, str], dict[int, RecommendationRuleRecord]] = defaultdict(dict)
    supported_indicators: set[str] = set()
    for rule in rules:
        rules_by_key[(rule.indicator, rule.sector, rule.soil_group)].append(rule)
        measures_by_context[(rule.sector, rule.soil_group)].setdefault(rule.measure_number, rule)
        supported_indicators.add(rule.indicator)
    frozen_rules_by_key = {key: tuple(value) for key, value in rules_by_key.items()}
    frozen_measures_by_context = {
        key: tuple(sorted(value.values(), key=lambda rule: (rule.order, rule.measure_number)))
        for key, value in measures_by_context.items()
    }
    return frozen_rules_by_key, frozen_measures_by_context, frozenset(supported_indicators)


def _normalize_contexts(
    dt_score: Mapping[str, object] | Sequence[Mapping[str, object]],
    rules: tuple[RecommendationRuleRecord, ...],
    crop_codes: object = None,
    soil_codes: object = None,
    strict: bool = False,
) -> tuple[list[_ParcelContext], list[dict[str, object]]]:
    rows = _coerce_rows(dt_score)
    crop_code_values = _coerce_parallel_values(crop_codes, len(rows))
    soil_code_values = _coerce_parallel_values(soil_codes, len(rows))
    _, measures_by_context, supported_indicators = _prepare_rule_index(rules)
    contexts: list[_ParcelContext] = []
    issues: list[dict[str, object]] = []
    for index, row in enumerate(rows, start=1):
        parcel_id = row.get("ID", index)
        row.setdefault("ID", parcel_id)
        crop_value = row.get("B_LU_BRP", crop_code_values[index - 1])
        soil_value = row.get("B_SOILTYPE_AGR", soil_code_values[index - 1])
        if crop_value is None or soil_value is None:
            message = "Both B_LU_BRP and B_SOILTYPE_AGR are required for recommendations."
            if strict:
                raise AssertionError(message) from None
            issues.append({"ID": parcel_id, "status": "invalid_input", "message": message})
            continue
        try:
            crop_code = BrpCropCode(int(crop_value))
            crop = crop_record(crop_code)
        except (TypeError, ValueError, AssertionError):
            message = "Unknown Dutch BRP crop code."
            if strict:
                raise AssertionError(message) from None
            issues.append({"ID": parcel_id, "status": "invalid_crop_code", "message": message})
            continue
        try:
            soil_code = AgriculturalSoilTypeCode(str(soil_value))
            soil = soil_record(soil_code)
        except (ValueError, AssertionError):
            message = "Unknown OBIC agricultural soil type code."
            if strict:
                raise AssertionError(message) from None
            issues.append({"ID": parcel_id, "status": "invalid_soil_code", "message": message})
            continue
        context_key = (crop.measure, soil.soiltype_m.value)
        if context_key not in measures_by_context:
            message = "No recommendation rules available for this crop measure sector and soil group."
            if strict:
                raise AssertionError(message) from None
            issues.append({"ID": parcel_id, "status": "no_rule_context", "message": message})
            continue
        scores: dict[str, float] = {}
        skipped_indicators: list[str] = []
        for key, value in row.items():
            if not isinstance(key, str) or not _is_indicator_column(key):
                continue
            if key not in supported_indicators:
                if strict:
                    raise AssertionError(f"Unsupported recommendation indicator: {key}")
                skipped_indicators.append(key)
                continue
            if value in (None, ""):
                skipped_indicators.append(key)
                continue
            try:
                score = float(value)
            except (TypeError, ValueError):
                if strict:
                    raise AssertionError(f"Indicator {key} must be numeric.") from None
                skipped_indicators.append(key)
                continue
            if not isfinite(score):
                if strict:
                    raise AssertionError(f"Indicator {key} must be finite.")
                skipped_indicators.append(key)
                continue
            scores[key] = score
        group_counts = {group: 0 for group in _GROUP_COLUMNS}
        for indicator in scores:
            group_counts[_indicator_group(indicator)] += 1
        if not scores:
            data_status = "missing"
        elif all(group_counts[group] > 0 for group in _GROUP_COLUMNS):
            data_status = "complete"
        else:
            data_status = "partial"
        contexts.append(
            _ParcelContext(
                parcel_id=parcel_id,
                crop_code=crop_code,
                soil_code=soil_code,
                sector=context_key[0],
                soil_group=context_key[1],
                scores=scores,
                group_counts=group_counts,
                used_indicators=tuple(sorted(scores)),
                skipped_indicators=tuple(sorted(set(skipped_indicators))),
                data_status=data_status,
            )
        )
    return contexts, issues


def _base_measure_row(parcel: _ParcelContext, rule: RecommendationRuleRecord) -> dict[str, object]:
    row: dict[str, object] = {
        "ID": parcel.parcel_id,
        "B_LU_BRP": parcel.crop_code,
        "B_SOILTYPE_AGR": parcel.soil_code,
        "m_nr": rule.measure_number,
        "measure_code": f"M{rule.measure_number}",
        "m_description": rule.description,
        "m_order": rule.order,
        "DATA_STATUS": parcel.data_status,
        "USED_INDICATORS": _join_text(parcel.used_indicators),
        "USED_INDICATOR_COUNT": len(parcel.used_indicators),
        "SKIPPED_INDICATORS": _join_text(parcel.skipped_indicators),
        "MISSING_GROUPS": _join_text(_missing_groups(parcel.group_counts)),
    }
    for group in _GROUP_COLUMNS:
        row[f"FS_{group}"] = 0.0
        row[f"TH_{group}"] = 0.0
        row[f"N_{group}"] = parcel.group_counts[group]
    return row


def _evaluate_measure_rules(
    dt_score: Mapping[str, object] | Sequence[Mapping[str, object]],
    rules: tuple[RecommendationRuleRecord, ...],
    extensive: bool = False,
    crop_codes: object = None,
    soil_codes: object = None,
    strict: bool = False,
) -> tuple[list[dict[str, object]], list[dict[str, object]]]:
    contexts, issues = _normalize_contexts(dt_score, rules, crop_codes=crop_codes, soil_codes=soil_codes, strict=strict)
    rules_by_key, measures_by_context, _ = _prepare_rule_index(rules)
    evaluated: list[dict[str, object]] = []
    for parcel in contexts:
        context_rules = measures_by_context[(parcel.sector, parcel.soil_group)]
        measure_rows = {rule.measure_number: _base_measure_row(parcel, rule) for rule in context_rules}
        if parcel.used_indicators:
            for indicator, score in parcel.scores.items():
                group = _indicator_group(indicator)
                cf = log(parcel.group_counts[group] + 1.0)
                matching_rules = rules_by_key.get((indicator, parcel.sector, parcel.soil_group), ())
                if not matching_rules:
                    if strict:
                        raise AssertionError(f"No recommendation rules found for {indicator}.")
                    continue
                for rule in matching_rules:
                    threshold = 1.0 if rule.threshold is not None and 0.0 <= score <= rule.threshold else 0.0
                    score_m = (
                        cf * (rule.applicability or 0.0) * (max(0.0, rule.effect) * threshold + min(0.0, rule.effect))
                    )
                    measure_row = measure_rows[rule.measure_number]
                    measure_row[f"FS_{group}"] = float(measure_row[f"FS_{group}"]) + rule.priority * score_m
                    measure_row[f"TH_{group}"] = float(measure_row[f"TH_{group}"]) + threshold
                    if extensive:
                        measure_row[_measure_effect_column(indicator)] = round(score_m, 2)
        evaluated.extend(measure_rows[rule.measure_number] for rule in context_rules)
    return evaluated, issues


def _group_recommendation_codes(rows: list[dict[str, object]], group: str) -> tuple[str | None, str | None, str | None]:
    if int(rows[0].get(f"N_{group}", 0)) == 0:
        return (None, None, None)
    ranked = sorted(rows, key=lambda row: (-float(row.get(f"FS_{group}", 0.0)), int(row.get("m_order", 0))))
    recommendations: list[str | None] = []
    for row in ranked[:3]:
        advice = f"M{int(row['m_nr'])}"
        if float(row.get(f"FS_{group}", 0.0)) == 0.0:
            advice = "M100"
        if float(row.get(f"TH_{group}", 0.0)) == 0.0:
            advice = "M0"
        recommendations.append(advice)
    while len(recommendations) < 3:
        recommendations.append(None)
    return tuple(recommendations)  # type: ignore[return-value]


def obic_evalmeasure(
    dt_score: Mapping[str, object] | Sequence[Mapping[str, object]],
    extensive: bool = False,
    strict: bool = False,
) -> list[dict[str, object]]:
    evaluated, _ = _evaluate_measure_rules(dt_score, load_recom_obic(), extensive=extensive, strict=strict)
    if extensive:
        return evaluated
    compact_rows: list[dict[str, object]] = []
    for row in evaluated:
        compact_rows.append(
            {key: value for key, value in row.items() if not key.startswith("M_") or key in {"MISSING_GROUPS"}}
        )
    return compact_rows


def obic_recommendations(dt_recom: Mapping[str, object] | Sequence[Mapping[str, object]]) -> list[dict[str, object]]:
    rows = _coerce_rows(dt_recom)
    grouped_rows: dict[int | str, list[dict[str, object]]] = defaultdict(list)
    order: list[int | str] = []
    for row in rows:
        parcel_id = row["ID"]
        if parcel_id not in grouped_rows:
            order.append(parcel_id)
        grouped_rows[parcel_id].append(row)
    output: list[dict[str, object]] = []
    for parcel_id in order:
        parcel_rows = grouped_rows[parcel_id]
        summary = {
            "ID": parcel_id,
            "DATA_STATUS": parcel_rows[0].get("DATA_STATUS"),
            "USED_INDICATORS": parcel_rows[0].get("USED_INDICATORS"),
            "USED_INDICATOR_COUNT": parcel_rows[0].get("USED_INDICATOR_COUNT"),
            "SKIPPED_INDICATORS": parcel_rows[0].get("SKIPPED_INDICATORS"),
            "MISSING_GROUPS": parcel_rows[0].get("MISSING_GROUPS"),
        }
        chem = _group_recommendation_codes(parcel_rows, "M_S_C")
        phys = _group_recommendation_codes(parcel_rows, "M_S_P")
        biol = _group_recommendation_codes(parcel_rows, "M_S_B")
        for index, code in enumerate(chem, start=1):
            summary[f"RM_C_{index}"] = code
        for index, code in enumerate(phys, start=1):
            summary[f"RM_P_{index}"] = code
        for index, code in enumerate(biol, start=1):
            summary[f"RM_B_{index}"] = code
        output.append(summary)
    return output


def obic_recommendations_bkp(
    dt_score: Mapping[str, object] | Sequence[Mapping[str, object]],
    B_LU_BRP: object = None,
    B_SOILTYPE_AGR: object = None,
    top_n: int = 5,
    strict: bool = False,
) -> list[dict[str, object]]:
    assert top_n > 0, "top_n must be positive."
    evaluated, issues = _evaluate_measure_rules(
        dt_score,
        load_recom_obic_bkp(),
        extensive=False,
        crop_codes=B_LU_BRP,
        soil_codes=B_SOILTYPE_AGR,
        strict=strict,
    )
    grouped_rows: dict[int | str, list[dict[str, object]]] = defaultdict(list)
    order: list[int | str] = []
    for row in evaluated:
        row["FS_M_S_T"] = (
            float(row.get("FS_M_S_C", 0.0)) + float(row.get("FS_M_S_P", 0.0)) + float(row.get("FS_M_S_B", 0.0))
        )
        parcel_id = row["ID"]
        if parcel_id not in grouped_rows:
            order.append(parcel_id)
        grouped_rows[parcel_id].append(row)
    output: list[dict[str, object]] = []
    for parcel_id in order:
        parcel_rows = grouped_rows[parcel_id]
        parcel_rows = sorted(parcel_rows, key=lambda row: (-float(row["FS_M_S_T"]), int(row["m_order"])))
        meta = parcel_rows[0]
        if int(meta.get("USED_INDICATOR_COUNT", 0)) == 0:
            output.append(
                {
                    "ID": parcel_id,
                    "order": 0,
                    "measure_code": None,
                    "m_nr": None,
                    "recommendation": None,
                    "status": "missing_indicator_data",
                    "message": "No usable recommendation indicators were supplied for this parcel.",
                    "DATA_STATUS": meta.get("DATA_STATUS"),
                    "USED_INDICATORS": meta.get("USED_INDICATORS"),
                    "USED_INDICATOR_COUNT": meta.get("USED_INDICATOR_COUNT"),
                    "SKIPPED_INDICATORS": meta.get("SKIPPED_INDICATORS"),
                    "MISSING_GROUPS": meta.get("MISSING_GROUPS"),
                }
            )
            continue
        for recommendation_order, row in enumerate(parcel_rows[:top_n], start=1):
            output.append(
                {
                    "ID": parcel_id,
                    "order": recommendation_order,
                    "measure_code": row["measure_code"],
                    "m_nr": row["m_nr"],
                    "recommendation": row["m_description"],
                    "score_total": row["FS_M_S_T"],
                    "status": row.get("DATA_STATUS"),
                    "USED_INDICATORS": row.get("USED_INDICATORS"),
                    "USED_INDICATOR_COUNT": row.get("USED_INDICATOR_COUNT"),
                    "SKIPPED_INDICATORS": row.get("SKIPPED_INDICATORS"),
                    "MISSING_GROUPS": row.get("MISSING_GROUPS"),
                }
            )
    output.extend(
        {
            "ID": issue["ID"],
            "order": 0,
            "measure_code": None,
            "m_nr": None,
            "recommendation": None,
            "score_total": None,
            "status": issue["status"],
            "message": issue["message"],
            "USED_INDICATORS": None,
            "USED_INDICATOR_COUNT": 0,
            "SKIPPED_INDICATORS": None,
            "MISSING_GROUPS": "chemical,physical,biological",
        }
        for issue in issues
    )
    return output


__all__ = [
    "adapt_field_scores_for_recommendations",
    "obic_evalmeasure",
    "obic_recommendations",
    "obic_recommendations_bkp",
]
