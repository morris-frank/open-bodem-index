from __future__ import annotations

import json
import sys
import unittest
from pathlib import Path
from tempfile import TemporaryDirectory

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "src"))

from open_bodem_index.bulk_density import calc_bulk_density  # noqa: E402
from open_bodem_index.cec import calc_aggregate_stability, calc_cec, ind_aggregate_stability, ind_cec  # noqa: E402
from open_bodem_index.crop_classification import calc_cropclass  # noqa: E402
from open_bodem_index.crop_rotation import calc_rotation_fraction  # noqa: E402
from open_bodem_index.crumbleability import calc_crumbleability, ind_crumbleability  # noqa: E402
from open_bodem_index.evaluate import cf_ind_importance, evaluate_logistic, evaluate_parabolic  # noqa: E402
from open_bodem_index.grass_age import calc_grass_age  # noqa: E402
from open_bodem_index.groundwater_recharge import calc_permeability, ind_gw_recharge, ind_permeability  # noqa: E402
from open_bodem_index.helpers import (
    _canonicalize_feature_properties,  # noqa: E402
    find_crop_code_by_english_name,
    load_property_aliases,
    match_geojson_properties,
    run_geojson_obic_pipeline,
)
from open_bodem_index.magnesium import calc_magnesium_availability, ind_magnesium  # noqa: E402
from open_bodem_index.makkink import calc_makkink  # noqa: E402
from open_bodem_index.metals import calc_copper_availability, calc_zinc_availability, ind_copper, ind_zinc  # noqa: E402
from open_bodem_index.nematode import ind_nematodes  # noqa: E402
from open_bodem_index.nitrogen import calc_nlv, ind_nitrogen  # noqa: E402
from open_bodem_index.obic_recommendations import (  # noqa: E402
    adapt_field_scores_for_recommendations,
    obic_evalmeasure,
    obic_recommendations,
    obic_recommendations_bkp,
)
from open_bodem_index.organic_carbon import calc_organic_carbon  # noqa: E402
from open_bodem_index.ph import calc_ph_delta, ind_ph  # noqa: E402
from open_bodem_index.phosphate_availability import (  # noqa: E402
    calc_phosphate_availability,
    ind_phosphate_availability,
)
from open_bodem_index.pmn import calc_pmn, ind_pmn  # noqa: E402
from open_bodem_index.potassium import calc_potassium_availability, ind_potassium  # noqa: E402
from open_bodem_index.precipitation_surplus import calc_psp, ind_psp  # noqa: E402
from open_bodem_index.resistance import ind_resistance  # noqa: E402
from open_bodem_index.root_depth import calc_root_depth  # noqa: E402
from open_bodem_index.sealing import calc_sealing_risk, ind_sealing  # noqa: E402
from open_bodem_index.sombalance import calc_sombalance  # noqa: E402
from open_bodem_index.types import (  # noqa: E402
    AgriculturalSoilTypeCode,
    NutrientCode,
    RotationCropGroup,
    WaterRetentionKind,
)
from open_bodem_index.wateravailability import calc_waterstressindex, ind_waterstressindex  # noqa: E402
from open_bodem_index.waterretention import (  # noqa: E402
    calc_waterretention,
    ind_waterretention,
    pF_curve,
    ptf_wosten_2001,
)
from open_bodem_index.winderodibility import calc_winderodibility, ind_winderodibility  # noqa: E402
from open_bodem_index.workability import calc_workability, ind_workability  # noqa: E402


class SoilFunctionTests(unittest.TestCase):
    def assertSequenceAlmostEqual(self, left: list[float], right: list[float], places: int = 7) -> None:
        self.assertEqual(len(left), len(right))
        for actual, expected in zip(left, right, strict=False):
            self.assertAlmostEqual(actual, expected, places=places)

    def test_evaluate_helpers(self) -> None:
        self.assertAlmostEqual(evaluate_logistic(5.0, 2.0, 3.0, 2.6), 0.9930435673, places=7)
        self.assertAlmostEqual(evaluate_parabolic(5.0, 8.0), 0.859375, places=7)
        self.assertAlmostEqual(cf_ind_importance(0.5), 1.4285714286, places=7)

    def test_core_soil_functions(self) -> None:
        self.assertEqual(calc_cec(85.0), 85.0)
        self.assertAlmostEqual(ind_cec(85.0), 0.85, places=7)
        distance = calc_aggregate_stability(True, 5.0, 5.0, 35.0, 2.8)
        self.assertAlmostEqual(distance, 0.3625942, places=6)
        self.assertAlmostEqual(ind_aggregate_stability(distance), 0.6374058, places=6)
        self.assertAlmostEqual(calc_bulk_density(organic_matter_pct=2.0, is_clay_like_soil=True), 1230.50744, places=4)
        self.assertAlmostEqual(calc_bulk_density(organic_matter_pct=6.5, clay_pct=28.0), 1059.5160969, places=4)
        self.assertAlmostEqual(calc_organic_carbon(5.0, 1000.0, 0.3), 87000.0, places=4)
        self.assertAlmostEqual(calc_crumbleability(5.0, 10.0, 6.0), 9.3, places=6)
        self.assertAlmostEqual(ind_crumbleability(10.0, 2014), 1.0, places=6)
        self.assertAlmostEqual(calc_sealing_risk(5.0, 20.0), 8.4375, places=6)
        self.assertAlmostEqual(ind_sealing(8.6, 2014), 0.9609441, places=6)
        self.assertAlmostEqual(ind_resistance(2.0), 0.266294851, places=6)
        self.assertAlmostEqual(calc_winderodibility(3732, 25.0, 15.0), 0.27, places=2)
        self.assertAlmostEqual(ind_winderodibility(0.21), 0.79, places=6)

    def test_hydraulic_helpers(self) -> None:
        self.assertAlmostEqual(pF_curve(2.2, 0.01, 0.35, 0.3, 1.6), 0.3009997376, places=6)
        self.assertAlmostEqual(pF_curve(-(10**12), 0.02, 0.55, 50.0, 20.0), 0.02, places=6)
        params = ptf_wosten_2001(clay_pct=25.0, loam_pct=40.0, organic_matter_pct=4.5)
        self.assertAlmostEqual(params.bulk_density_g_per_cm3, 1.2961713618, places=6)
        self.assertAlmostEqual(params.theta_s, 0.4866212218, places=6)
        self.assertAlmostEqual(
            calc_waterretention(25.0, 60.0, 15.0, 6.0, output=WaterRetentionKind.PLANT_AVAILABLE_WATER),
            59.0008258024,
            places=6,
        )
        self.assertAlmostEqual(
            calc_waterretention(25.0, 60.0, 15.0, 6.0, output=WaterRetentionKind.KSAT), 92.66, places=2
        )
        self.assertAlmostEqual(
            ind_waterretention(62.17101, output=WaterRetentionKind.PLANT_AVAILABLE_WATER), 0.8085646985, places=6
        )
        self.assertAlmostEqual(ind_waterretention(7.9, output=WaterRetentionKind.KSAT), 0.1760538474, places=6)
        self.assertAlmostEqual(calc_permeability(5.0, 20.0, 50.0, 3.0), 8023.31, places=2)
        self.assertAlmostEqual(ind_permeability(80.0), 0.8048572227, places=6)

    def test_crop_lookup_functions(self) -> None:
        self.assertEqual(calc_root_depth(265), 0.1)
        self.assertEqual(calc_root_depth(1079), 0.25)
        self.assertEqual(calc_cropclass(235, AgriculturalSoilTypeCode.COVER_SAND, NutrientCode.PHOSPHORUS), "class3")
        self.assertEqual(
            [
                calc_cropclass(code, AgriculturalSoilTypeCode.COVER_SAND, NutrientCode.POTASSIUM)
                for code in [2789, 2951, 256, 236, 2715, 3732, 2713, 257, 383, 814]
            ],
            ["class1", "class1", "class1", "class4", "class1", "class2", "class2", "class3", "class4", "class4"],
        )
        self.assertEqual(calc_grass_age([1, 1, 1, 1, "A"], [265, 265, 1079, 1079, 1079]), [2, 1, 0, 0, 0])
        self.assertEqual(
            calc_rotation_fraction([1, 1, 1, 1, "A"], [265, 265, 1079, 1079, 1079], RotationCropGroup.GRASS),
            [0.5, 0.5, 0.5, 0.5, 0.0],
        )
        makkink = calc_makkink(265)
        self.assertEqual(len(makkink), 12)
        self.assertEqual(makkink[0].crop_makkink, "grasland")
        self.assertEqual(makkink[0].month, 1)
        self.assertAlmostEqual(makkink[0].mcf, 0.8, places=6)

    def test_english_crop_name_lookup(self) -> None:
        sugar_beet = find_crop_code_by_english_name("sugar beet")
        self.assertEqual(sugar_beet.crop_code, 256)
        self.assertIn("sugar", sugar_beet.crop_name_en)
        self.assertEqual(sugar_beet.crop_name_nl, "bieten, suiker-")
        silage_maize = find_crop_code_by_english_name("silage maize")
        self.assertEqual(silage_maize.crop_code, 259)
        self.assertIn("maize", silage_maize.crop_name_en)
        self.assertEqual(silage_maize.crop_name_nl, "mais, snij-")

    def test_obic_recommendations_partial_indicator_support(self) -> None:
        score_row = {
            "ID": 1,
            "B_LU_BRP": 256,
            "B_SOILTYPE_AGR": "rivierklei",
            "I_C_PH": 0.5,
            "I_C_P": 0.5,
            "I_P_CR": 0.5,
        }
        measure_rows = obic_evalmeasure(score_row)
        self.assertEqual(len(measure_rows), 11)
        self.assertEqual(measure_rows[0]["DATA_STATUS"], "partial")
        self.assertEqual(measure_rows[0]["MISSING_GROUPS"], "biological")
        recommendations = obic_recommendations(measure_rows)
        self.assertEqual(
            recommendations,
            [
                {
                    "ID": 1,
                    "DATA_STATUS": "partial",
                    "USED_INDICATORS": "I_C_P,I_C_PH,I_P_CR",
                    "USED_INDICATOR_COUNT": 3,
                    "SKIPPED_INDICATORS": None,
                    "MISSING_GROUPS": "biological",
                    "RM_C_1": "M1",
                    "RM_C_2": "M8",
                    "RM_C_3": "M2",
                    "RM_P_1": "M1",
                    "RM_P_2": "M11",
                    "RM_P_3": "M2",
                    "RM_B_1": None,
                    "RM_B_2": None,
                    "RM_B_3": None,
                }
            ],
        )

    def test_adapt_field_scores_for_recommendations(self) -> None:
        adapted = adapt_field_scores_for_recommendations(
            {
                "field_id": "parcel-1",
                "crop_code": 256,
                "soil_code": AgriculturalSoilTypeCode.RIVER_CLAY,
                "ph_score": 0.91,
                "phosphate_score": 0.68,
                "crumbleability_score": 0.77,
                "aggregate_stability_score": 0.63,
                "resistance_score": 0.55,
                "pmn_score": 0.72,
                "I_C_PH": 0.99,
                "unused_value": 123,
            }
        )
        self.assertEqual(
            adapted,
            {
                "ID": "parcel-1",
                "B_LU_BRP": 256,
                "B_SOILTYPE_AGR": AgriculturalSoilTypeCode.RIVER_CLAY,
                "I_C_PH": 0.99,
                "I_C_P": 0.68,
                "I_P_CR": 0.77,
                "I_P_CEC": 0.63,
                "I_B_DI": 0.55,
                "I_B_SF": 0.72,
            },
        )
        measure_rows = obic_evalmeasure(adapted)
        self.assertEqual(len(measure_rows), 11)
        self.assertEqual(measure_rows[0]["USED_INDICATOR_COUNT"], 6)

    def test_obic_recommendations_bkp_graceful_failure(self) -> None:
        recommendations = obic_recommendations_bkp(
            [{"ID": 2, "I_C_PH": 0.5}],
            B_LU_BRP=[256],
            B_SOILTYPE_AGR=["rivierklei"],
            top_n=2,
        )
        self.assertEqual([row["measure_code"] for row in recommendations], ["M1", "M8"])
        self.assertTrue(all(row["status"] == "partial" for row in recommendations))
        invalid = obic_recommendations_bkp(
            [{"ID": 3, "B_LU_BRP": 999999, "B_SOILTYPE_AGR": "rivierklei", "I_C_PH": 0.5}],
            top_n=1,
        )
        self.assertEqual(
            invalid,
            [
                {
                    "ID": 3,
                    "order": 0,
                    "measure_code": None,
                    "m_nr": None,
                    "recommendation": None,
                    "score_total": None,
                    "status": "invalid_crop_code",
                    "message": "Unknown Dutch BRP crop code.",
                    "USED_INDICATORS": None,
                    "USED_INDICATOR_COUNT": 0,
                    "SKIPPED_INDICATORS": None,
                    "MISSING_GROUPS": "chemical,physical,biological",
                }
            ],
        )

    def test_phosphate_and_ph(self) -> None:
        self.assertAlmostEqual(calc_phosphate_availability(3732, p_water_mg_p2o5_per_l=24.0), 2.4, places=6)
        self.assertAlmostEqual(
            calc_phosphate_availability(259, p_al_mg_p2o5_per_100g=20.0, p_cacl2_mg_p_per_l=3.0),
            3.3333333333,
            places=6,
        )
        self.assertAlmostEqual(
            calc_phosphate_availability(265, p_al_mg_p2o5_per_100g=20.0, p_cacl2_mg_p_per_l=3.0),
            4.998,
            places=3,
        )
        self.assertAlmostEqual(ind_phosphate_availability(2.0), 0.3804136420, places=6)
        self.assertAlmostEqual(
            calc_ph_delta(265, AgriculturalSoilTypeCode.RIVER_CLAY, 5.0, 20.0, 6.0, 0.0, 0.3, 0.2, 0.0, 0.1, 0.4),
            0.3,
            places=6,
        )
        self.assertAlmostEqual(ind_ph(0.2), 0.9550805632, places=6)

    def test_precipitation_surplus(self) -> None:
        self.assertSequenceAlmostEqual(
            [
                calc_psp(code, green)
                for code, green in zip([233, 256, 266, 259, 2014], [False, False, False, False, False], strict=False)
            ],
            [417.695, 413.397, 209.475, 375.464, 430.452],
            places=3,
        )
        self.assertSequenceAlmostEqual(
            [
                calc_psp(code, green)
                for code, green in zip([233, 256, 266, 259, 2014], [True, True, True, True, True], strict=False)
            ],
            [400.749, 374.510, 209.475, 336.577, 391.565],
            places=3,
        )
        self.assertAlmostEqual(calc_psp(2014, True, 9, 3), 384.844, places=3)
        self.assertAlmostEqual(calc_psp(6794, True, 8, 4), 573.156, places=3)
        self.assertSequenceAlmostEqual(
            [ind_psp(value, 233) for value in [100, 200, 300, 350, 400]],
            [0.2004361, 0.4270854, 0.7578583, 0.8822281, 0.9504961],
            places=6,
        )

    def test_potassium_magnesium_metals(self) -> None:
        self.assertAlmostEqual(
            calc_potassium_availability(3732, AgriculturalSoilTypeCode.COVER_SAND, 7.9, 1.7, 5.6, 122, 1.6, 95),
            10.13,
            places=1,
        )
        self.assertAlmostEqual(ind_potassium(10.13, 3732, AgriculturalSoilTypeCode.COVER_SAND, 7.9), 0.61, places=2)
        self.assertAlmostEqual(
            calc_magnesium_availability(265, AgriculturalSoilTypeCode.SEA_CLAY, 4.2, 26.0, 7.04, 191, 2.9, 146, 107),
            77.49,
            places=2,
        )
        self.assertAlmostEqual(ind_magnesium(80.0, 265, AgriculturalSoilTypeCode.SEA_CLAY), 0.6791786992, places=6)
        self.assertSequenceAlmostEqual(
            [
                calc_copper_availability(3732, 4.0, 15.0, 85.0, 1300.0, value)
                for value in [1.0, 34.1666667, 67.3333333, 100.5, 133.6666667, 166.8333333, 200.0]
            ],
            [1.97, 6.34, 7.93, 9.06, 9.96, 10.71, 11.38],
            places=2,
        )
        self.assertAlmostEqual(
            calc_zinc_availability(3732, AgriculturalSoilTypeCode.SEA_CLAY, 4.5, 100.0), 8.04, places=2
        )
        self.assertAlmostEqual(ind_copper(1.97, 265), 0.17, places=2)
        self.assertAlmostEqual(ind_zinc(29.97), 0.50957991, places=6)

    def test_nitrogen_pmn_and_som(self) -> None:
        self.assertAlmostEqual(
            calc_nlv(265, AgriculturalSoilTypeCode.RIVER_CLAY, 5000, 4.0, 86000.0, 1300.0, 2.0), 204.22254, places=4
        )
        self.assertSequenceAlmostEqual(
            [ind_nitrogen(value, 265) for value in [-30, 20, 70, 120, 170, 220]],
            [0.0, 0.2653061, 0.75, 0.9795918, 1.0, 1.0],
            places=6,
        )
        self.assertAlmostEqual(calc_pmn(265, AgriculturalSoilTypeCode.RIVER_CLAY, 65.0), 74.21, places=2)
        self.assertAlmostEqual(ind_pmn(65.0), 0.9998971701, places=6)
        self.assertAlmostEqual(calc_sombalance(3732, 7.92, 63.0, 65.0, 3.0, True), 1117.0, places=0)

    def test_workability_and_waterstress_indicator(self) -> None:
        self.assertSequenceAlmostEqual(
            [
                calc_workability(*values)
                for values in [
                    (15.6, 16.7, 233, AgriculturalSoilTypeCode.SEA_CLAY, 173, 21, 400),
                    (13.6, 30.5, 234, AgriculturalSoilTypeCode.SEA_CLAY, 139, 18, 400),
                    (4.3, 11.8, 236, AgriculturalSoilTypeCode.COVER_SAND, 106, 62, 400),
                    (22.6, 36.6, 256, AgriculturalSoilTypeCode.SEA_CLAY, 144, 70, 400),
                    (1.9, 9.2, 259, AgriculturalSoilTypeCode.COVER_SAND, 115, 49, 400),
                    (2.9, 8.6, 265, AgriculturalSoilTypeCode.COVER_SAND, 113, 81, 400),
                    (3.1, 10.6, 265, AgriculturalSoilTypeCode.PEAT, 42, 9, 400),
                    (4.3, 11.8, 317, AgriculturalSoilTypeCode.COVER_SAND, 106, 62, 400),
                    (15.6, 16.7, 2014, AgriculturalSoilTypeCode.SEA_CLAY, 173, 21, 400),
                    (1.9, 9.2, 259, AgriculturalSoilTypeCode.MEUSE_CLAY, 115, 49, 400),
                ]
            ],
            [0.57, 0.45, 0.54, 0.84, 0.80, 1.0, 0.0, 0.76, 0.66, 0.66],
            places=2,
        )
        self.assertAlmostEqual(ind_workability(0.75, 256), 0.5, places=6)
        self.assertAlmostEqual(ind_waterstressindex(5.0), 0.9674567564, places=6)
        self.assertAlmostEqual(ind_waterstressindex(9.0), 0.9182277594, places=6)

    def test_geojson_pipeline_computes_outputs_and_recommendations(self) -> None:
        with TemporaryDirectory() as tmp_dir:
            geojson_path = Path(tmp_dir) / "parcel.geojson"
            feature_collection = {
                "type": "FeatureCollection",
                "features": [
                    {
                        "type": "Feature",
                        "geometry": None,
                        "properties": {
                            "field_id": "parcel-1",
                            "B_LU_BRP": 256,
                            "B_SOILTYPE_AGR": "rivierklei",
                            "A_SOM_LOI": 3.6,
                            "A_CLAY_MI": 18.0,
                            "A_SILT_MI": 27.0,
                            "A_SAND_MI": 55.0,
                            "A_PH_CC": 6.8,
                            "A_P_WA": 28.0,
                            "B_SC_WENR": "laag",
                        },
                    }
                ],
            }
            geojson_path.write_text(json.dumps(feature_collection))
            overview = run_geojson_obic_pipeline(geojson_path, interactive=False)
            self.assertEqual(overview["status"], "completed")
            self.assertEqual(overview["unmatched_property_count"], 0)
            self.assertIn("phosphate_score", overview["computed_properties"])
            self.assertIn("RM_C_1", overview["recommendation_properties"])

            computed_output = json.loads(Path(overview["computed_output_path"]).read_text())
            computed_properties = computed_output["features"][0]["properties"]
            self.assertIn("phosphate_score", computed_properties)
            self.assertIn("waterretention_value", computed_properties)

            recommendation_output = json.loads(Path(overview["recommendation_output_path"]).read_text())
            recommendation_properties = recommendation_output["features"][0]["properties"]
            self.assertEqual(recommendation_properties["ID"], "parcel-1")
            self.assertEqual(recommendation_properties["A_SOM_LOI"], 3.6)
            self.assertEqual(recommendation_properties["B_LU_BRP"], 256)
            self.assertIn("BKP_STATUS", recommendation_properties)

    def test_geojson_pipeline_reports_unmatched_and_gracefully_handles_missing_recommendation_context(self) -> None:
        with TemporaryDirectory() as tmp_dir:
            geojson_path = Path(tmp_dir) / "parcel.geojson"
            feature_collection = {
                "type": "FeatureCollection",
                "features": [
                    {
                        "type": "Feature",
                        "geometry": None,
                        "properties": {
                            "field_id": "parcel-2",
                            "soil_organic_matter": 4.2,
                            "clay_pct": 16.0,
                            "mystery_measurement": 12.0,
                        },
                    }
                ],
            }
            geojson_path.write_text(json.dumps(feature_collection))
            overview = run_geojson_obic_pipeline(geojson_path, interactive=False)
            self.assertEqual(overview["status"], "completed")
            self.assertGreaterEqual(overview["unmatched_property_count"], 2)

            unmatched_report = json.loads(Path(overview["unmatched_report_path"]).read_text())
            unmatched_names = {row["property"] for row in unmatched_report["unmatched_properties"]}
            self.assertIn("soil_organic_matter", unmatched_names)
            self.assertIn("mystery_measurement", unmatched_names)
            first_unmatched = unmatched_report["unmatched_properties"][0]
            self.assertIn("suggested_variables", first_unmatched)
            self.assertIn("description_en", first_unmatched["suggested_variables"][0])
            self.assertIn("unit", first_unmatched["suggested_variables"][0])

            recommendation_output = json.loads(Path(overview["recommendation_output_path"]).read_text())
            recommendation_properties = recommendation_output["features"][0]["properties"]
            self.assertEqual(recommendation_properties["BKP_STATUS"], "invalid_input")
            self.assertEqual(recommendation_properties["DATA_STATUS"], "invalid")

    def test_default_property_alias_config_is_variable_to_matches_mapping(self) -> None:
        aliases = load_property_aliases()
        self.assertIn("A_SOM_LOI", aliases)
        self.assertIn("om", [entry.match for entry in aliases["A_SOM_LOI"]])
        self.assertIn("chemistry__soil organic matter (%)", [entry.match for entry in aliases["A_SOM_LOI"]])
        self.assertIn("chemistry__ph cacl2", [entry.match for entry in aliases["A_PH_CC"]])
        self.assertIn("chemistry__phosphate as p2o5 (mg/100g)", [entry.match for entry in aliases["A_P_AL"]])
        self.assertIn("physics__clay (%)", [entry.match for entry in aliases["A_CLAY_MI"]])
        self.assertIn("field_id", [entry.match for entry in aliases["ID"]])
        total_n_alias = next(entry for entry in aliases["A_N_RT"] if entry.match == "chemistry__total nitrogen (%)")
        self.assertEqual(total_n_alias.conversion, "percent_to_mg_per_kg")
        total_ic_alias = next(
            entry for entry in aliases["A_CACO3_IF"] if entry.match == "chemistry__total inorganic carbon (%)"
        )
        self.assertEqual(total_ic_alias.conversion, "percent_inorganic_carbon_to_percent_caco3")

    def test_alias_conversions_apply_to_canonical_obic_values(self) -> None:
        feature_collection = {
            "type": "FeatureCollection",
            "features": [
                {
                    "type": "Feature",
                    "geometry": None,
                    "properties": {
                        "Chemistry__Total nitrogen (%)": 0.25,
                        "Chemistry__Copper (mg/kg)": 1.4,
                        "Chemistry__Magnesium (mg/100g)": 18.0,
                        "Chemistry__Total inorganic carbon (%)": 0.6,
                    },
                }
            ],
        }
        match_result = match_geojson_properties(feature_collection, load_property_aliases())
        canonical_values, conflicts = _canonicalize_feature_properties(
            feature_collection["features"][0]["properties"],
            match_result["matched_properties"],
        )
        self.assertEqual(conflicts, {})
        self.assertAlmostEqual(canonical_values["A_N_RT"], 2500.0, places=6)
        self.assertAlmostEqual(canonical_values["organic_n_mg_per_kg"], 2500.0, places=6)
        self.assertAlmostEqual(canonical_values["A_CU_CC"], 1400.0, places=6)
        self.assertAlmostEqual(canonical_values["copper_cacl2_ug_per_kg"], 1400.0, places=6)
        self.assertAlmostEqual(canonical_values["A_MG_CC"], 180.0, places=6)
        self.assertAlmostEqual(canonical_values["magnesium_cacl2_mg_per_kg"], 180.0, places=6)
        self.assertAlmostEqual(canonical_values["A_CACO3_IF"], 5.0, places=6)

    def test_soil_type_value_aliases_map_to_obic_soil_codes(self) -> None:
        feature_collection = {
            "type": "FeatureCollection",
            "features": [
                {
                    "type": "Feature",
                    "geometry": None,
                    "properties": {
                        "B_SOILTYPE_AGR": "cHn21",
                    },
                }
            ],
        }
        match_result = match_geojson_properties(feature_collection, load_property_aliases())
        canonical_values, conflicts = _canonicalize_feature_properties(
            feature_collection["features"][0]["properties"],
            match_result["matched_properties"],
        )
        self.assertEqual(conflicts, {})
        self.assertEqual(canonical_values["B_SOILTYPE_AGR"], AgriculturalSoilTypeCode.COVER_SAND)
        self.assertEqual(canonical_values["soil_code"], AgriculturalSoilTypeCode.COVER_SAND)

        peaty_clay_feature = {
            "type": "Feature",
            "geometry": None,
            "properties": {
                "B_SOILTYPE_AGR": "iWp",
            },
        }
        peaty_clay_values, peaty_clay_conflicts = _canonicalize_feature_properties(
            peaty_clay_feature["properties"],
            match_result["matched_properties"],
        )
        self.assertEqual(peaty_clay_conflicts, {})
        self.assertEqual(peaty_clay_values["B_SOILTYPE_AGR"], AgriculturalSoilTypeCode.PEATY_CLAY)

    def test_skipped_modules_raise_short_errors(self) -> None:
        with self.assertRaisesRegex(NotImplementedError, "groundwater classes"):
            ind_gw_recharge()
        with self.assertRaisesRegex(NotImplementedError, "HELP and groundwater codes"):
            calc_waterstressindex()
        with self.assertRaisesRegex(NotImplementedError, "hard to come by"):
            ind_nematodes()


if __name__ == "__main__":
    unittest.main()
