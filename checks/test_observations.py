"""Disconnected product qualification regressions."""
from pathlib import Path
from tempfile import TemporaryDirectory
from unittest import TestCase

import numpy as np
import rasterio
from rasterio.transform import from_origin, rowcol

from src.data.sentinel5p import Sentinel5PClient
from src.fixtures import DATA, DEMO_FILES, fixture_frame, verify_bundle


class ExportTests(TestCase):
    def test_retired_exports(self):
        for purpose in ("benchmark", "operational"):
            with self.assertRaisesRegex(ValueError, "unqualified"):
                verify_bundle(purpose=purpose)
        with TemporaryDirectory() as directory:
            (Path(directory) / next(iter(DEMO_FILES))).write_bytes(b"changed")
            with self.assertRaisesRegex(ValueError, "digest"):
                verify_bundle(Path(directory))

    def test_native_intersections(self):
        frame, candidates = fixture_frame()
        client = Sentinel5PClient(DATA)
        grid = client.load_ch4_raster()
        flags = client.load_ch4_raster("India_Methane_Hotspot_Map.tif")
        self.assertEqual((grid.crs, grid.transform, grid.data.shape),
                         (flags.crs, flags.transform, flags.data.shape))
        self.assertEqual((grid.valid.sum(), (~grid.valid).sum()), (31151, 64429))
        self.assertEqual((len(frame), len(candidates), flags.data.sum()), (171, 5, 522))
        y, x = rowcol(grid.transform, frame.longitude, frame.latitude)
        self.assertTrue(((y >= 0) & (x >= 0) & (y < 295) & (x < 324)).all())
        self.assertEqual(flags.data[y, x].sum(), 53)
        self.assertEqual((~grid.valid[y, x]).sum(), 1)
        self.assertTrue((flags.valid & (flags.data == 0) & ~grid.valid).any())
        for raster, binary in ((grid, False), (flags, True)):
            mean, support = raster.aggregate(4, binary=binary)
            self.assertEqual(support.sum() * 16, raster.valid.sum())
            self.assertAlmostEqual(np.nansum(mean * support * 16), raster.data.sum(), places=5)

    def test_projected_masks(self):
        from os import pathsep
        from rasterio._env import get_proj_data_search_paths, set_proj_data_search_path
        with TemporaryDirectory() as folder, rasterio.Env(PROJ_NETWORK="OFF"):
            self.addCleanup(set_proj_data_search_path, pathsep.join(get_proj_data_search_paths()))
            set_proj_data_search_path(str(Path(rasterio.__file__).parent / "proj_data"))
            path = Path(folder) / "partial.tif"
            with rasterio.open(path, "w", driver="GTiff", width=4, height=2, count=1,
                               dtype="float32", crs="EPSG:3857", nodata=-99,
                               transform=from_origin(100, 200, 10, 10)) as dst:
                dst.write(np.array([[0, 4, -99, np.inf], [8, np.nan, -np.inf, -99]], "f4"), 1)
                dst.write_mask(np.array([[255]*4, [0, 255, 255, 255]], "uint8"))
            grid = Sentinel5PClient(Path(folder)).load_ch4_raster(path.name)
            self.assertEqual(grid.crs, "EPSG:3857")
            self.assertEqual(grid.data.mean(), 2)
            mean, support = grid.aggregate(2)
            np.testing.assert_equal(mean, [[2, np.nan]])
            np.testing.assert_equal(support, [[0.5, 0]])


class OpportunityTests(TestCase):
    def test_independent_support_and_weights(self):
        from dataclasses import replace
        from src.data.opportunities import Pass, composite

        a = Pass("a", "1", "r1", "2024-03-15T00:00Z", (-1, -1, 1, 1), 5000, 1, "clear", 1800, 2)
        b = replace(a, granule="b", orbit="2", timestamp="2024-03-15T03:00Z",
                    support=.5, value_ppb=1860, precision_ppb=1)
        gaps = [replace(a, granule="c", orbit="3", qa="cloud"),
                replace(a, granule="d", orbit="4", support=0),
                replace(a, granule="e", orbit="5", precision_ppb=None)]
        rows = [replace(a, granule="f", support=.1), a, a, b, *gaps]
        for order in (rows, reversed(rows)):
            out = composite(0, 0, order)
            self.assertEqual((out["valid"], out["opportunities"], out["valid_support"]), (2, 5, 1.5))
            self.assertAlmostEqual(out["mean_ppb"], 1840, delta=1e-9)
            self.assertCountEqual([r["decision"] for r in out["ledger"]],
                                  ["overlap", "selected", "duplicate", "selected",
                                   "rejected", "unavailable", "rejected"])
        for missing in ([], gaps):
            self.assertIsNone(composite(0, 0, missing)["mean_ppb"])
        with self.assertRaises(ValueError):
            composite(0, 0, [a, replace(a, revision="r2")])
