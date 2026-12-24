import tempfile
import unittest
from pathlib import Path

import numpy as np

import terrain_quality


class TerrainQualityTests(unittest.TestCase):
    def test_identical_surfaces_have_zero_error(self):
        y, x = np.mgrid[0:20, 0:30]
        h = 100 + x * 0.5 + y * 1.25
        report = terrain_quality.compare_arrays(h, h.copy(), 10, 10, "EPSG:32634")
        self.assertEqual(report["elevation_error_m"]["mae"], 0)
        self.assertEqual(report["elevation_error_m"]["rmse"], 0)
        self.assertEqual(report["slope_error_degrees"]["mae"], 0)

    def test_constant_vertical_offset_is_reported_as_bias(self):
        y, x = np.mgrid[0:20, 0:30]
        h = 20 + x * 0.3 + y * 0.7
        report = terrain_quality.compare_arrays(h, h + 4.5, 10, 10)
        self.assertAlmostEqual(report["elevation_error_m"]["bias"], 4.5)
        self.assertAlmostEqual(report["elevation_error_m"]["mae"], 4.5)
        self.assertAlmostEqual(report["elevation_error_m"]["rmse"], 4.5)
        self.assertAlmostEqual(report["slope_error_degrees"]["mae"], 0)

    def test_nodata_is_excluded_and_overlap_is_reported(self):
        h = np.arange(400, dtype=float).reshape(20, 20)
        candidate = h.copy()
        candidate[:5] = np.nan
        report = terrain_quality.compare_arrays(h, candidate, 25, 25)
        self.assertEqual(report["overlap"]["valid_pixels"], 300)
        self.assertEqual(report["overlap"]["valid_fraction"], 0.75)

    def test_too_little_overlap_is_rejected(self):
        h = np.full((4, 4), np.nan)
        with self.assertRaisesRegex(ValueError, "overlapping valid pixels"):
            terrain_quality.compare_arrays(h, h, 25, 25)

    def test_geotiff_alignment_and_report(self):
        try:
            import rasterio
            from rasterio.transform import from_origin
        except ImportError:
            self.skipTest("rasterio is not installed")
        with tempfile.TemporaryDirectory() as tmp:
            ref_path, candidate_path = Path(tmp) / "reference.tif", Path(tmp) / "candidate.tif"
            h = np.add.outer(np.arange(20, dtype=np.float32), np.arange(30, dtype=np.float32))
            profile = {"driver": "GTiff", "height": 20, "width": 30, "count": 1,
                       "dtype": "float32", "crs": "EPSG:32634", "transform": from_origin(500000, 6600000, 25, 25)}
            with rasterio.open(ref_path, "w", **profile) as dst:
                dst.write(h, 1)
            with rasterio.open(candidate_path, "w", **profile) as dst:
                dst.write(h + 2.0, 1)
            report = terrain_quality.compare_files(ref_path, candidate_path)
            self.assertAlmostEqual(report["elevation_error_m"]["bias"], 2.0, places=5)
            self.assertAlmostEqual(report["elevation_error_m"]["mae"], 2.0, places=5)


if __name__ == "__main__":
    unittest.main()
