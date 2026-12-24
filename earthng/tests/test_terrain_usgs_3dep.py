"""Unit tests for USGS TNM 3DEP discovery helpers."""
import unittest
from unittest.mock import patch

import terrain_usgs_3dep


class TnmDiscoveryTests(unittest.TestCase):
    def test_discovers_only_one_third_arc_second_dem_datasets(self):
        payload = {"items": [
            {"name": "1/3 arc-second DEM"},
            {"name": "1 arc-second DEM"},
            {"name": "1/3 arc-second Elevation Source"},
            {"name": "1/3 arc-second DEM"},
        ]}
        with patch.object(terrain_usgs_3dep, "_get_json", return_value=payload):
            self.assertEqual(terrain_usgs_3dep.discover_datasets(), ["1/3 arc-second DEM"])

    def test_invalid_bbox_rejected_before_network(self):
        with self.assertRaisesRegex(ValueError, "valid WGS84"):
            terrain_usgs_3dep.discover_products([1, 2, 0, 3], ["DEM"])

    def test_paginates_and_deduplicates_products(self):
        responses = [
            {"total": 2, "items": [
                {"sourceId": "a", "title": "tile a", "downloadURL": "https://example.org/a.tif"},
            ]},
            {"total": 2, "items": [
                {"sourceId": "a", "title": "tile a duplicate", "downloadURL": "https://example.org/a.tif"},
                {"sourceId": "b", "title": "tile b", "downloadURL": "https://example.org/b.tif"},
            ]},
        ]
        with patch.object(terrain_usgs_3dep, "_get_json", side_effect=responses):
            result = terrain_usgs_3dep.discover_products(
                [-114.58, 48.44, -114.42, 48.56], ["1/3 arc-second DEM"], page_size=1
            )
        self.assertEqual([item["source_id"] for item in result], ["a", "b"])


if __name__ == "__main__":
    unittest.main()
