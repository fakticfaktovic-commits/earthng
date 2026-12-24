"""Tests for DEM reference manifest validation."""
import hashlib
import tempfile
import unittest
from pathlib import Path

import terrain_reference


CATALOGUE = {"sites": [{"id": "test_site", "bbox": [0, 0, 1, 1]}]}


def sample_manifest(path="site/reference.tif"):
    return {"schema_version": 1, "datasets": [{
        "id": "test_dem", "site_id": "test_site", "path": path,
        "source_url": "https://example.org/dem", "product": "Example DEM",
        "acquisition_date": "2024-01-02", "downloaded_at": "2026-12-24T12:00:00Z",
        "surface_model": "DTM", "horizontal_crs": "EPSG:32631",
        "vertical_datum": "Example vertical datum", "nominal_resolution_m": 10,
        "documented_vertical_accuracy_m": None, "license": "Example licence",
        "sha256": "a" * 64,
    }]}


class TerrainReferenceManifestTests(unittest.TestCase):
    def test_valid_manifest(self):
        self.assertEqual(len(terrain_reference.validate_manifest(sample_manifest(), CATALOGUE)["datasets"]), 1)

    def test_rejects_path_traversal(self):
        with self.assertRaisesRegex(ValueError, "must not escape"):
            terrain_reference.validate_manifest(sample_manifest("../outside.tif"), CATALOGUE)

    def test_rejects_unknown_site(self):
        manifest = sample_manifest()
        manifest["datasets"][0]["site_id"] = "missing"
        with self.assertRaisesRegex(ValueError, "site_id"):
            terrain_reference.validate_manifest(manifest, CATALOGUE)

    def test_rejects_bad_checksum(self):
        manifest = sample_manifest()
        manifest["datasets"][0]["sha256"] = "not-a-hash"
        with self.assertRaisesRegex(ValueError, "sha256"):
            terrain_reference.validate_manifest(manifest, CATALOGUE)

    def test_rejects_invalid_resolution_metadata(self):
        manifest = sample_manifest()
        manifest["datasets"][0]["nominal_resolution_m"] = 0
        with self.assertRaisesRegex(ValueError, "nominal_resolution"):
            terrain_reference.validate_manifest(manifest, CATALOGUE)

    def test_geotiff_metadata_and_checksum(self):
        try:
            import rasterio
            import numpy as np
            from rasterio.transform import from_origin
        except ImportError:
            self.skipTest("rasterio is not installed")
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            raster_dir = root / "site"
            raster_dir.mkdir()
            raster_path = raster_dir / "reference.tif"
            profile = {"driver": "GTiff", "height": 20, "width": 20, "count": 1,
                       "dtype": "float32", "crs": "EPSG:32631",
                       "transform": from_origin(166000, 221, 10, 10), "nodata": -9999}
            with rasterio.open(raster_path, "w", **profile) as dst:
                dst.write(np.ones((20, 20), dtype="float32"), 1)
            manifest = sample_manifest()
            manifest["datasets"][0]["sha256"] = hashlib.sha256(raster_path.read_bytes()).hexdigest()
            catalogue = {"sites": [{"id": "test_site", "bbox": [0.0, 0.0, 0.002, 0.002]}]}
            result = terrain_reference.inspect_dataset(manifest["datasets"][0], root, catalogue["sites"][0])
            self.assertEqual(result["crs"], "EPSG:32631")
            self.assertEqual(result["pixel_size_m"], [10.0, 10.0])


if __name__ == "__main__":
    unittest.main()
