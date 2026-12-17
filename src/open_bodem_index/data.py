from __future__ import annotations

from csv import DictReader
from dataclasses import dataclass
from functools import cache
from pathlib import Path

from .types import (
    AgriculturalSoilTypeCode,
    BrpCropCode,
    CropCategoryCode,
    CropNitrogenGroupCode,
    CropPhosphorusCode,
    CropWaterStressCode,
    NutrientSoilGroupCode,
    SeasonYieldLossCode,
    WorkabilitySoilGroupCode,
)


@dataclass(frozen=True)
class SoilRecord:
    code: AgriculturalSoilTypeCode
    soiltype_ph: int
    soiltype_n: NutrientSoilGroupCode
    soiltype_m: WorkabilitySoilGroupCode


@dataclass(frozen=True)
class WeatherRecord:
    month: int
    temperature_mean: float
    precipitation_mean: float
    et_mean: float


@dataclass(frozen=True)
class CrumbleabilityRecord:
    crop_group: int
    lower: float
    upper: float


@dataclass(frozen=True)
class PhDeltaRecord:
    table: str
    lutum_low: float | None
    lutum_high: float | None
    om_low: float
    om_high: float
    potato_low: float | None
    potato_high: float | None
    sugarbeet_low: float | None
    sugarbeet_high: float | None
    ph_optimum: float


@dataclass(frozen=True)
class SeasonRecord:
    landuse: str
    req_days_pre_glg: int
    req_days_post_glg: int
    total_days: int
    derving: SeasonYieldLossCode
    soiltype_m: WorkabilitySoilGroupCode


@dataclass(frozen=True)
class CropRecord:
    code: BrpCropCode
    name: str
    waterstress: CropWaterStressCode
    intensity: str
    eos: float
    eos_residue: float
    category: CropCategoryCode
    rotation: str
    crumbleability_group: int
    phosphate_group: CropPhosphorusCode
    sealing_group: str
    crop_n: CropNitrogenGroupCode
    crop_k: str
    measure: str
    season: str
    makkink: str


@dataclass(frozen=True)
class CropNameRecord:
    code: BrpCropCode
    name_en: str
    name_nl: str


@dataclass(frozen=True)
class RecommendationRuleRecord:
    measure_number: int
    description: str
    priority: float
    threshold: float | None
    order: int
    soil_function: str
    indicator: str
    effect: float
    sector: str
    soil_group: str
    applicability: float | None


@dataclass(frozen=True)
class ColumnDescriptionRecord:
    column: str
    column_type: str
    description_nl: str
    description_en: str
    unit: str
    method: str


def _data_dir() -> Path:
    return Path(__file__).resolve().parent / "data"


def _as_float(value: str) -> float:
    return float(value)


def _as_int(value: str) -> int:
    return int(value)


def _as_optional_float(value: str) -> float | None:
    return None if value == "" else float(value)


@cache
def load_column_descriptions_obic() -> dict[str, ColumnDescriptionRecord]:
    records: dict[str, ColumnDescriptionRecord] = {}
    with (_data_dir() / "column_description.obic.csv").open() as handle:
        for row in DictReader(handle):
            column = row["column"]
            records[column] = ColumnDescriptionRecord(
                column=column,
                column_type=row["type"],
                description_nl=row["description_nl"],
                description_en=row["description_en"],
                unit=row["unit"],
                method=row["method"],
            )
    return records


@cache
def load_measurement_column_descriptions() -> dict[str, ColumnDescriptionRecord]:
    return {
        column: record
        for column, record in load_column_descriptions_obic().items()
        if record.column_type == "measurement"
    }


@cache
def load_crops_obic() -> dict[BrpCropCode, CropRecord]:
    records: dict[BrpCropCode, CropRecord] = {}
    with (_data_dir() / "crops.obic.csv").open() as handle:
        for row in DictReader(handle):
            code = BrpCropCode(_as_int(row["crop_code"]))
            records[code] = CropRecord(
                code=code,
                name=row["crop_name"],
                waterstress=CropWaterStressCode(row["crop_waterstress"]),
                intensity=row["crop_intensity"],
                eos=_as_float(row["crop_eos"]),
                eos_residue=_as_float(row["crop_eos_residue"]),
                category=CropCategoryCode(row["crop_category"]),
                rotation=row["crop_rotation"],
                crumbleability_group=_as_int(row["crop_crumbleability"]),
                phosphate_group=CropPhosphorusCode(row["crop_phosphate"]),
                sealing_group=row["crop_sealing"],
                crop_n=CropNitrogenGroupCode(row["crop_n"]),
                crop_k=row["crop_k"],
                measure=row["crop_measure"],
                season=row["crop_season"],
                makkink=row["crop_makkink"],
            )
    return records


@cache
def load_crop_names() -> dict[BrpCropCode, CropNameRecord]:
    records: dict[BrpCropCode, CropNameRecord] = {}
    with (_data_dir() / "crop_names.csv").open() as handle:
        for row in DictReader(handle):
            code = BrpCropCode(_as_int(row["crop_code"]))
            name_en = row["crop_name"]
            name_nl = row.get("crop_name_nl", row["crop_name"])
            records[code] = CropNameRecord(code=code, name_en=name_en, name_nl=name_nl)
    return records


def _load_recommendation_rules(file_name: str) -> tuple[RecommendationRuleRecord, ...]:
    records: list[RecommendationRuleRecord] = []
    with (_data_dir() / file_name).open() as handle:
        for row in DictReader(handle):
            records.append(
                RecommendationRuleRecord(
                    measure_number=_as_int(row["m_nr"]),
                    description=row["m_description"],
                    priority=_as_float(row["m_prio"]),
                    threshold=_as_optional_float(row["m_threshold"]),
                    order=_as_int(row["m_order"]),
                    soil_function=row["m_soilfunction"],
                    indicator=row["indicator"],
                    effect=_as_float(row["m_effect"]),
                    sector=row["m_sector"],
                    soil_group=row["m_soiltype"],
                    applicability=_as_optional_float(row["m_applicability"]),
                )
            )
    return tuple(records)


@cache
def load_recom_obic() -> tuple[RecommendationRuleRecord, ...]:
    return _load_recommendation_rules("recom.obic.csv")


@cache
def load_recom_obic_bkp() -> tuple[RecommendationRuleRecord, ...]:
    return _load_recommendation_rules("recom.obic_bkp.csv")


@cache
def load_soils_obic() -> dict[AgriculturalSoilTypeCode, SoilRecord]:
    records: dict[AgriculturalSoilTypeCode, SoilRecord] = {}
    with (_data_dir() / "soils.obic.csv").open() as handle:
        for row in DictReader(handle):
            code = AgriculturalSoilTypeCode(row["soiltype"])
            records[code] = SoilRecord(
                code=code,
                soiltype_ph=_as_int(row["soiltype.ph"]),
                soiltype_n=NutrientSoilGroupCode(row["soiltype.n"]),
                soiltype_m=WorkabilitySoilGroupCode(row["soiltype.m"]),
            )
    return records


@cache
def load_weather_obic() -> dict[int, WeatherRecord]:
    records: dict[int, WeatherRecord] = {}
    with (_data_dir() / "weather.obic.csv").open() as handle:
        for row in DictReader(handle):
            month = _as_int(row["month"])
            records[month] = WeatherRecord(
                month=month,
                temperature_mean=_as_float(row["A_TEMP_MEAN"]),
                precipitation_mean=_as_float(row["A_PREC_MEAN"]),
                et_mean=_as_float(row["A_ET_MEAN"]),
            )
    return records


@cache
def load_crops_makkink() -> dict[str, dict[int, float]]:
    records: dict[str, dict[int, float]] = {}
    with (_data_dir() / "crops.makkink.csv").open() as handle:
        for row in DictReader(handle):
            records[row["crop_makkink"]] = {month: _as_float(row[str(month)]) for month in range(1, 13)}
    return records


@cache
def load_eval_crumbleability() -> dict[int, CrumbleabilityRecord]:
    records: dict[int, CrumbleabilityRecord] = {}
    with (_data_dir() / "eval.crumbleability.csv").open() as handle:
        for row in DictReader(handle):
            crop_group = _as_int(row["crop_group"])
            records[crop_group] = CrumbleabilityRecord(
                crop_group=crop_group,
                lower=_as_float(row["lower"]),
                upper=_as_float(row["upper"]),
            )
    return records


@cache
def load_tbl_ph_delta() -> tuple[PhDeltaRecord, ...]:
    records: list[PhDeltaRecord] = []
    with (_data_dir() / "tbl.ph.delta.csv").open() as handle:
        for row in DictReader(handle):
            records.append(
                PhDeltaRecord(
                    table=row["table"],
                    lutum_low=_as_optional_float(row["lutum.low"]),
                    lutum_high=_as_optional_float(row["lutum.high"]),
                    om_low=_as_float(row["om.low"]),
                    om_high=_as_float(row["om.high"]),
                    potato_low=_as_optional_float(row["potato.low"]),
                    potato_high=_as_optional_float(row["potato.high"]),
                    sugarbeet_low=_as_optional_float(row["sugarbeet.low"]),
                    sugarbeet_high=_as_optional_float(row["sugarbeet.high"]),
                    ph_optimum=_as_float(row["ph.optimum"]),
                )
            )
    return tuple(records)


@cache
def load_season_obic() -> dict[tuple[str, WorkabilitySoilGroupCode], SeasonRecord]:
    records: dict[tuple[str, WorkabilitySoilGroupCode], SeasonRecord] = {}
    with (_data_dir() / "season.obic.csv").open() as handle:
        for row in DictReader(handle):
            soiltype_m = WorkabilitySoilGroupCode(row["soiltype.m"])
            records[(row["landuse"], soiltype_m)] = SeasonRecord(
                landuse=row["landuse"],
                req_days_pre_glg=_as_int(row["req_days_pre_glg"]),
                req_days_post_glg=_as_int(row["req_days_post_glg"]),
                total_days=_as_int(row["total_days"]),
                derving=SeasonYieldLossCode(row["derving"]),
                soiltype_m=soiltype_m,
            )
    return records


def crop_record(crop_code: BrpCropCode) -> CropRecord:
    records = load_crops_obic()
    assert crop_code in records, "Unknown Dutch BRP crop code."
    return records[crop_code]


def soil_record(soil_code: AgriculturalSoilTypeCode) -> SoilRecord:
    soil_code = AgriculturalSoilTypeCode(soil_code)
    records = load_soils_obic()
    if soil_code not in records:
        print(soil_code)
    assert soil_code in records, "Unknown OBIC agricultural soil type code."
    return records[soil_code]
