"""Structural checks for the global terrain validation-site catalogue."""
import json
from pathlib import Path
import unittest


CATALOGUE = Path(__file__).resolve().parents[2] / "research" / "terrain" / "validation-sites.json"


class TerrainValidationSitesTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.catalogue = json.loads(CATALOGUE.read_text(encoding="utf-8"))

    def test_catalogue_has_unique_sites_and_wgs84_bounds(self):
        sites = self.catalogue["sites"]
        ids = [site["id"] for site in sites]
        self.assertGreaterEqual(len(sites), 10)
        self.assertEqual(len(ids), len(set(ids)))
        for site in sites:
            with self.subTest(site=site["id"]):
                west, south, east, north = site["bbox"]
                lon, lat = site["center"]
                self.assertLessEqual(-180, west)
                self.assertLessEqual(east, 180)
                self.assertLessEqual(-90, south)
                self.assertLessEqual(north, 90)
                self.assertLess(west, east)
                self.assertLess(south, north)
                self.assertTrue(west <= lon <= east)
                self.assertTrue(south <= lat <= north)
                self.assertGreater(site["scale_m"], 0)
                self.assertTrue(site["reference"])
                self.assertTrue(site["checks"])

    def test_dsm_caveats_are_explicit_for_surface_sensitive_sites(self):
        by_id = {site["id"]: site for site in self.catalogue["sites"]}
        for site_id in ("amazon_forest", "netherlands_coast", "mississippi_delta",
                        "estonia_forest_lakes", "vilnius_hilly_urban"):
            self.assertIn("caveat", by_id[site_id])


if __name__ == "__main__":
    unittest.main()
