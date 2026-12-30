"""Unit tests for core.py database and priority scoring logic."""

from pathlib import Path
import tempfile
import unittest

import core


class TestCore(unittest.TestCase):
    def setUp(self):
        self.tmpdir = tempfile.TemporaryDirectory()
        self.db_path = Path(self.tmpdir.name) / "test.db"
        core.init_db(self.db_path)

    def tearDown(self):
        self.tmpdir.cleanup()

    def test_seed_demo_data_is_idempotent(self):
        core.seed_demo_data(self.db_path)
        core.seed_demo_data(self.db_path)
        farmer = core.get_farmer_by_id(1001, self.db_path)
        self.assertIsNotNone(farmer)
        self.assertEqual(farmer["name"], "Ramesh Kumar")

    def test_get_farmer_by_contact(self):
        core.seed_demo_data(self.db_path)
        self.assertEqual(core.get_farmer_by_contact("9812345678", self.db_path)["farmer_id"], 1002)
        self.assertIsNone(core.get_farmer_by_contact("0000000000", self.db_path))

    def test_crops_info_covers_all_soil_season_pairs(self):
        for soil in core.SOILS:
            for season in core.SEASONS:
                self.assertIn((soil, season), core.CROPS_INFO)

    def test_calculate_need_score_priority_and_validation(self):
        high = core.calculate_need_score(area=1.5, condition_idx=3, resource_idx=0)
        low = core.calculate_need_score(area=6.0, condition_idx=1, resource_idx=0)
        self.assertGreater(high, low)
        with self.assertRaises(ValueError):
            core.calculate_need_score(area=0, condition_idx=1, resource_idx=0)
        with self.assertRaises(ValueError):
            core.calculate_need_score(area=2.0, condition_idx=9, resource_idx=0)


if __name__ == "__main__":
    unittest.main()
