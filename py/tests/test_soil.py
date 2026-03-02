from __future__ import annotations

import sys
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))

from R.bulk_density import calc_bulk_density  # noqa: E402
from R.cec import calc_aggregate_stability, calc_cec, ind_aggregate_stability, ind_cec  # noqa: E402
from R.crop_classification import calc_cropclass  # noqa: E402
from R.crop_rotation import calc_rotation_fraction  # noqa: E402
from R.crumbleability import calc_crumbleability, ind_crumbleability  # noqa: E402
from R.evaluate import cf_ind_importance, evaluate_logistic, evaluate_parabolic  # noqa: E402
from R.grass_age import calc_grass_age  # noqa: E402
from R.groundwater_recharge import calc_permeability, ind_gw_recharge, ind_permeability  # noqa: E402
from R.helpers import find_crop_code_by_english_name  # noqa: E402
from R.magnesium import calc_magnesium_availability, ind_magnesium  # noqa: E402
from R.makkink import calc_makkink  # noqa: E402
from R.metals import calc_copper_availability, calc_zinc_availability, ind_copper, ind_zinc  # noqa: E402
from R.nematode import ind_nematodes  # noqa: E402
from R.nitrogen import calc_nlv, ind_nitrogen  # noqa: E402
from R.obic_recommendations import obic_evalmeasure, obic_recommendations, obic_recommendations_bkp  # noqa: E402
from R.organic_carbon import calc_organic_carbon  # noqa: E402
from R.ph import calc_ph_delta, ind_ph  # noqa: E402
from R.phosphate_availability import calc_phosphate_availability, ind_phosphate_availability  # noqa: E402
from R.pmn import calc_pmn, ind_pmn  # noqa: E402
from R.potassium import calc_potassium_availability, ind_potassium  # noqa: E402
from R.precipitation_surplus import calc_psp, ind_psp  # noqa: E402
from R.resistance import ind_resistance  # noqa: E402
from R.root_depth import calc_root_depth  # noqa: E402
from R.sealing import calc_sealing_risk, ind_sealing  # noqa: E402
from R.sombalance import calc_sombalance  # noqa: E402
from R.types import AgriculturalSoilTypeCode, NutrientCode, RotationCropGroup, WaterRetentionKind  # noqa: E402
from R.wateravailability import calc_waterstressindex, ind_waterstressindex  # noqa: E402
from R.waterretention import calc_waterretention, ind_waterretention, pF_curve, ptf_wosten_2001  # noqa: E402
from R.winderodibility import calc_winderodibility, ind_winderodibility  # noqa: E402
from R.workability import calc_workability, ind_workability  # noqa: E402


class SoilFunctionTests(unittest.TestCase):
    def assertSequenceAlmostEqual(self, left: list[float], right: list[float], places: int = 7) -> None:
        self.assertEqual(len(left), len(right))
        for actual, expected in zip(left, right):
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
        params = ptf_wosten_2001(clay_pct=25.0, loam_pct=40.0, organic_matter_pct=4.5)
        self.assertAlmostEqual(params.bulk_density_g_per_cm3, 1.2961713618, places=6)
        self.assertAlmostEqual(params.theta_s, 0.4866212218, places=6)
        self.assertAlmostEqual(
            calc_waterretention(25.0, 60.0, 15.0, 6.0, output=WaterRetentionKind.PLANT_AVAILABLE_WATER),
            59.0008258024,
            places=6,
        )
        self.assertAlmostEqual(calc_waterretention(25.0, 60.0, 15.0, 6.0, output=WaterRetentionKind.KSAT), 92.66, places=2)
        self.assertAlmostEqual(ind_waterretention(62.17101, output=WaterRetentionKind.PLANT_AVAILABLE_WATER), 0.8085646985, places=6)
        self.assertAlmostEqual(ind_waterretention(7.9, output=WaterRetentionKind.KSAT), 0.1760538474, places=6)
        self.assertAlmostEqual(calc_permeability(5.0, 20.0, 50.0, 3.0), 8023.31, places=2)
        self.assertAlmostEqual(ind_permeability(80.0), 0.8048572227, places=6)

    def test_crop_lookup_functions(self) -> None:
        self.assertEqual(calc_root_depth(265), 0.1)
        self.assertEqual(calc_root_depth(1079), 0.25)
        self.assertEqual(calc_cropclass(235, AgriculturalSoilTypeCode.COVER_SAND, NutrientCode.PHOSPHORUS), "class3")
        self.assertEqual(
            [calc_cropclass(code, AgriculturalSoilTypeCode.COVER_SAND, NutrientCode.POTASSIUM) for code in [2789, 2951, 256, 236, 2715, 3732, 2713, 257, 383, 814]],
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
            4.5713471199,
            places=6,
        )
        self.assertAlmostEqual(ind_phosphate_availability(2.0), 0.3804136420, places=6)
        self.assertAlmostEqual(calc_ph_delta(265, AgriculturalSoilTypeCode.RIVER_CLAY, 5.0, 20.0, 6.0, 0.0, 0.3, 0.2, 0.0, 0.1, 0.4), 0.3, places=6)
        self.assertAlmostEqual(ind_ph(0.2), 0.9550805632, places=6)

    def test_precipitation_surplus(self) -> None:
        self.assertSequenceAlmostEqual(
            [calc_psp(code, green) for code, green in zip([233, 256, 266, 259, 2014], [False, False, False, False, False])],
            [417.695, 413.397, 209.475, 375.464, 430.452],
            places=3,
        )
        self.assertSequenceAlmostEqual(
            [calc_psp(code, green) for code, green in zip([233, 256, 266, 259, 2014], [True, True, True, True, True])],
            [400.749, 374.510, 209.475, 336.577, 391.565],
            places=3,
        )
        self.assertAlmostEqual(calc_psp(2014, True, 9, 3), 384.844, places=3)
        self.assertAlmostEqual(calc_psp(6794, True, 8, 4), 573.156, places=3)
        self.assertSequenceAlmostEqual(
            [ind_psp(value, 233) for value in [100, 200, 300, 350, 400]],
            [0.01831531, 0.13497224, 0.75785828, 0.96893680, 0.99731747],
            places=6,
        )

    def test_potassium_magnesium_metals(self) -> None:
        self.assertAlmostEqual(calc_potassium_availability(3732, AgriculturalSoilTypeCode.COVER_SAND, 7.9, 1.7, 5.6, 122, 1.6, 95), 10.13, places=1)
        self.assertAlmostEqual(ind_potassium(10.13, 3732, AgriculturalSoilTypeCode.COVER_SAND, 7.9), 0.61, places=2)
        self.assertAlmostEqual(calc_magnesium_availability(265, AgriculturalSoilTypeCode.SEA_CLAY, 4.2, 26.0, 7.04, 191, 2.9, 146, 107), 77.49, places=2)
        self.assertAlmostEqual(ind_magnesium(80.0, 265, AgriculturalSoilTypeCode.SEA_CLAY), 0.6791786992, places=6)
        self.assertSequenceAlmostEqual(
            [calc_copper_availability(3732, 4.0, 15.0, 85.0, 1300.0, value) for value in [1.0, 34.1666667, 67.3333333, 100.5, 133.6666667, 166.8333333, 200.0]],
            [1.97, 6.34, 7.93, 9.06, 9.96, 10.71, 11.38],
            places=2,
        )
        self.assertAlmostEqual(calc_zinc_availability(3732, AgriculturalSoilTypeCode.SEA_CLAY, 4.5, 100.0), 8.04, places=2)
        self.assertAlmostEqual(ind_copper(1.97, 265), 0.17, places=2)
        self.assertAlmostEqual(ind_zinc(29.97), 0.50957991, places=6)

    def test_nitrogen_pmn_and_som(self) -> None:
        self.assertAlmostEqual(calc_nlv(265, AgriculturalSoilTypeCode.RIVER_CLAY, 5000, 4.0, 86000.0, 1300.0, 2.0), 204.22254, places=4)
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

    def test_skipped_modules_raise_short_errors(self) -> None:
        with self.assertRaisesRegex(NotImplementedError, "groundwater classes"):
            ind_gw_recharge()
        with self.assertRaisesRegex(NotImplementedError, "HELP and groundwater codes"):
            calc_waterstressindex()
        with self.assertRaisesRegex(NotImplementedError, "hard to come by"):
            ind_nematodes()


if __name__ == "__main__":
    unittest.main()
