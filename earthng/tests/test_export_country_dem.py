"""Tests for lossless extraction of native country elevation grids."""
import json
from pathlib import Path
import tempfile
import unittest
import zipfile

import numpy as np

import country_format as binary
import export_country_dem as exporter


class CountryDemExportTests(unittest.TestCase):
    def make_archive(self, path, fixed):
        heights = [12.3, 12.4, 12.5, 13.0, 13.1, 13.2, 14.0, 14.1, 14.2]
        cell = {
            "terrain": {"rect": [0, 0, 1000, 1000], "nx": 3, "ny": 3, "heights": heights},
            "roads": [], "junctions": [], "buildings": [], "areas": [], "lines": [], "points": [],
        }
        payload = binary.encode_cell(cell, [0, 0])
        block, mask = binary.encode_block({0: payload}, fixed=fixed)
        root = "earthng/countries/test"
        region = {
            "schemaVersion": 2, "id": "r0", "sourceFormat": "earthng-features-v2",
            "cellSize": 1000, "blockCells": 8,
            "frame": {"crs": "EPSG:32636", "origin": [500000, 5500000]},
            "blocks": {"0_0": {"path": f"/{root}/regions/r0/blocks/0_0.bin", "mask": mask}},
        }
        country = {"kind": "earthng-country", "regions": [
            {"id": "r0", "manifest": f"/{root}/regions/r0/manifest.json"}]}
        with zipfile.ZipFile(path, "w") as archive:
            archive.writestr(f"{root}/manifest.json", json.dumps(country))
            archive.writestr(f"{root}/regions/r0/manifest.json", json.dumps(region))
            archive.writestr(f"{root}/regions/r0/blocks/0_0.bin", block)

    def test_reads_v2_and_v3_blocks_without_resampling(self):
        for fixed in (False, True):
            with self.subTest(fixed=fixed), tempfile.TemporaryDirectory() as directory:
                pack = Path(directory) / "country.zip"
                self.make_archive(pack, fixed)
                with zipfile.ZipFile(pack) as archive:
                    meta, grids = exporter.read_region(
                        archive, "earthng/countries/test",
                        {"id": "r0", "manifest": "/earthng/countries/test/regions/r0/manifest.json"})
                self.assertEqual(meta["frame"]["crs"], "EPSG:32636")
                self.assertEqual(set(grids), {(0, 0)})
                grid, step = grids[(0, 0)]
                self.assertEqual(step, 500)
                np.testing.assert_allclose(grid.ravel(), [12.3, 12.4, 12.5, 13.0, 13.1, 13.2, 14.0, 14.1, 14.2],
                                           atol=1e-9, rtol=0)


if __name__ == "__main__":
    unittest.main()
