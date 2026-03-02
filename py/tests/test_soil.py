from __future__ import annotations

import sys
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))

from R.bulk_density import calc_bulk_density  # noqa: E402
from R.cec import calc_aggregate_stability, calc_cec, ind_aggregate_stability, ind_cec  # noqa: E402
from R.crumbleability import calc_crumbleability, ind_crumbleability  # noqa: E402
from R.evaluate import cf_ind_importance, evaluate_logistic, evaluate_parabolic  # noqa: E402
from R.groundwater_recharge import calc_permeability, ind_gw_recharge, ind_permeability  # noqa: E402
from R.nematode import ind_nematodes  # noqa: E402
from R.organic_carbon import calc_organic_carbon  # noqa: E402
from R.phosphate_availability import calc_phosphate_availability, ind_phosphate_availability  # noqa: E402
from R.resistance import ind_resistance  # noqa: E402
from R.sealing import calc_sealing_risk  # noqa: E402
from R.waterretention import calc_waterretention, ind_waterretention, pF_curve, ptf_wosten_2001  # noqa: E402


class SoilFunctionTests(unittest.TestCase):
    def test_evaluate_helpers(self) -> None:
        self.assertAlmostEqual(evaluate_logistic(5.0, 2.0, 3.0, 2.6), 0.9930435673, places=7)
        self.assertAlmostEqual(evaluate_parabolic(5.0, 8.0), 0.859375, places=7)
        self.assertAlmostEqual(cf_ind_importance(0.5), 1.4285714286, places=7)

    def test_cec_functions(self) -> None:
        self.assertEqual(calc_cec(85.0), 85.0)
        self.assertEqual(ind_cec(85.0), 0.85)

    def test_aggregate_stability_functions(self) -> None:
        distance = calc_aggregate_stability(
            is_sandy_soil=True,
            organic_matter_pct=5.0,
            potassium_occupancy_pct=5.0,
            calcium_occupancy_pct=35.0,
            magnesium_occupancy_pct=2.8,
        )
        self.assertAlmostEqual(distance, 0.3625942, places=6)
        self.assertAlmostEqual(ind_aggregate_stability(distance), 0.6374058, places=6)

    def test_bulk_density(self) -> None:
        self.assertAlmostEqual(calc_bulk_density(organic_matter_pct=2.0, is_clay_like_soil=True), 1230.50744, places=4)
        self.assertAlmostEqual(calc_bulk_density(organic_matter_pct=6.5, clay_pct=28.0), 1059.5160969, places=4)

    def test_organic_carbon(self) -> None:
        self.assertAlmostEqual(
            calc_organic_carbon(organic_matter_pct=5.0, bulk_density_kg_per_m3=1000.0, root_depth_m=0.3),
            87000.0,
            places=4,
        )

    def test_crumbleability(self) -> None:
        self.assertAlmostEqual(calc_crumbleability(organic_matter_pct=5.0, clay_pct=10.0, ph_cacl2=6.0), 9.3, places=6)

    def test_sealing_risk(self) -> None:
        self.assertAlmostEqual(calc_sealing_risk(organic_matter_pct=5.0, clay_pct=20.0), 8.4375, places=6)

    def test_resistance(self) -> None:
        self.assertAlmostEqual(ind_resistance(2.0), 0.266294851, places=6)

    def test_hydraulic_helpers(self) -> None:
        self.assertAlmostEqual(pF_curve(2.2, 0.01, 0.35, 0.3, 1.6), 0.3009997376, places=6)
        params = ptf_wosten_2001(clay_pct=25.0, loam_pct=40.0, organic_matter_pct=4.5)
        self.assertAlmostEqual(params.bulk_density_g_per_cm3, 1.2961713618, places=6)
        self.assertAlmostEqual(params.theta_s, 0.4866212218, places=6)

    def test_waterretention(self) -> None:
        self.assertAlmostEqual(
            calc_waterretention(25.0, 60.0, 15.0, 6.0, output="plant available water"),
            59.0008258024,
            places=6,
        )
        self.assertAlmostEqual(calc_waterretention(25.0, 60.0, 15.0, 6.0, output="Ksat"), 92.66, places=2)
        self.assertAlmostEqual(ind_waterretention(62.17101, output="plant available water"), 0.8085646985, places=6)
        self.assertAlmostEqual(ind_waterretention(7.9, output="Ksat"), 0.1760538474, places=6)

    def test_permeability(self) -> None:
        self.assertAlmostEqual(
            calc_permeability(clay_pct=5.0, sand_pct=20.0, silt_pct=50.0, organic_matter_pct=3.0),
            8023.31,
            places=2,
        )
        self.assertAlmostEqual(ind_permeability(80.0), 0.8048572227, places=6)

    def test_phosphate_availability(self) -> None:
        self.assertAlmostEqual(
            calc_phosphate_availability(crop_group="arable", p_water_mg_p2o5_per_l=24.0),
            2.4,
            places=6,
        )
        self.assertAlmostEqual(
            calc_phosphate_availability(
                crop_group="maize",
                p_al_mg_p2o5_per_100g=20.0,
                p_cacl2_mg_p_per_l=3.0,
            ),
            3.3333333333,
            places=6,
        )
        self.assertAlmostEqual(ind_phosphate_availability(2.0), 0.380413642, places=6)

    def test_skipped_modules_raise_short_errors(self) -> None:
        with self.assertRaisesRegex(NotImplementedError, "crop lookup"):
            ind_crumbleability(10.0, 256)
        with self.assertRaisesRegex(NotImplementedError, "groundwater classes"):
            ind_gw_recharge()
        with self.assertRaisesRegex(NotImplementedError, "hard to come by"):
            ind_nematodes()


if __name__ == "__main__":
    unittest.main()
